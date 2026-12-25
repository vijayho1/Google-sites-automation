"""
Google Sites Automation - Asset Manager
=======================================
Coordinates asset requests, lifecycle transitions, provider dispatching,
and site definition resolution.
"""

from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple
import os

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, AssetResult, Asset, AssetManifest
from models.site import SiteDefinition, PageConfig, SectionConfig
from models.elements import ImageElement, ContentBlockElement, ImageCarouselElement

from assets.providers.base import AssetProvider
from assets.providers.chart import ChartProvider
from assets.providers.graph import GraphProvider
from assets.providers.tinkercad import TinkercadProvider
from assets.providers.code import CodeSnippetProvider
from assets.providers.circuit import CircuitProvider
from assets.providers.diagram import DiagramProvider
from assets.providers.web_image import WebImageProvider


class AssetManager:
    """
    Central manager for requesting, acquiring, tracking, and resolving assets.
    """

    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = output_dir or Path("assets/generated")
        self.manifest = AssetManifest()
        self.providers: List[AssetProvider] = []
        self._register_default_providers()

    def _register_default_providers(self):
        """Register default suite of built-in providers."""
        self.providers.append(ChartProvider())
        self.providers.append(GraphProvider())
        self.providers.append(TinkercadProvider())
        self.providers.append(CodeSnippetProvider())
        self.providers.append(CircuitProvider())
        self.providers.append(DiagramProvider())
        self.providers.append(WebImageProvider())

    def register_provider(self, provider: AssetProvider):
        """Register a custom or external provider."""
        self.providers.insert(0, provider)  # Give custom providers priority

    def request_asset(self, request: AssetRequest) -> AssetResult:
        """
        Process an AssetRequest through its lifecycle:
        REQUESTED -> GENERATING -> RESOLVED/FAILED -> VALIDATED -> READY
        """
        # Initial tracking
        asset = Asset(
            id=request.id,
            kind=request.kind,
            status=AssetStatus.GENERATING,
            spec=request.spec,
            metadata=request.metadata,
        )
        self.manifest.add_asset(asset)

        # Dispatch to capable provider
        provider = None
        for p in self.providers:
            if p.can_handle(request.kind):
                provider = p
                break

        if not provider:
            error_msg = f"No provider found capable of handling asset kind: '{request.kind}'"
            asset.status = AssetStatus.FAILED
            asset.error = error_msg
            self.manifest.add_asset(asset)
            return AssetResult(id=request.id, status=AssetStatus.FAILED, error=error_msg)

        # Resolve asset
        result = provider.resolve(request, self.output_dir)

        if result.status == AssetStatus.RESOLVED and result.path:
            # Validate generated file
            resolved_path = Path(result.path)
            if resolved_path.exists() and resolved_path.stat().st_size > 0:
                asset.status = AssetStatus.READY
                asset.path = str(resolved_path.resolve())
                asset.metadata.update(result.metadata)
            else:
                asset.status = AssetStatus.FAILED
                asset.error = f"Generated asset file not found or empty: {result.path}"
                result.status = AssetStatus.FAILED
                result.error = asset.error
        else:
            asset.status = AssetStatus.FAILED
            asset.error = result.error or "Asset resolution failed"

        self.manifest.add_asset(asset)
        return result

    def get_resolved_path(self, asset_id: str) -> Optional[str]:
        """Lookup resolved filesystem path for an asset ID."""
        return self.manifest.get_resolved_path(asset_id)

    def resolve_site_assets(self, site: SiteDefinition) -> Tuple[SiteDefinition, List[str]]:
        """
        Traverse the entire site definition, resolving all asset_id references
        into local paths compatible with the Playwright renderer.
        Returns (resolved_site_definition, list_of_unresolved_errors).
        """
        errors = []

        def _resolve_section(sec: SectionConfig):
            # Section background image
            if sec.image_asset_id and not sec.image_path:
                path = self.get_resolved_path(sec.image_asset_id)
                if path:
                    sec.image_path = path
                else:
                    errors.append(f"Section '{sec.name}': Unresolved image_asset_id '{sec.image_asset_id}'")

            # Section elements
            for el in sec.elements:
                if isinstance(el, ImageElement):
                    if el.asset_id and not el.path:
                        path = self.get_resolved_path(el.asset_id)
                        if path:
                            el.path = path
                        else:
                            errors.append(f"Image element: Unresolved asset_id '{el.asset_id}'")

                elif isinstance(el, ContentBlockElement):
                    if el.asset_id and not el.image_path:
                        path = self.get_resolved_path(el.asset_id)
                        if path:
                            el.image_path = path
                        else:
                            errors.append(f"ContentBlock: Unresolved asset_id '{el.asset_id}'")

                    for item in el.items:
                        if item.asset_id and not item.image_path:
                            path = self.get_resolved_path(item.asset_id)
                            if path:
                                item.image_path = path
                            else:
                                errors.append(f"ContentBlock item: Unresolved asset_id '{item.asset_id}'")

                elif isinstance(el, ImageCarouselElement):
                    resolved_images = []
                    for img_ref in el.images:
                        path = self.get_resolved_path(img_ref)
                        resolved_images.append(path if path else img_ref)
                    el.images = resolved_images

        # 1. Home header
        if site.header and site.header.image_asset_id and not site.header.image:
            path = self.get_resolved_path(site.header.image_asset_id)
            if path:
                site.header.image = path
            else:
                errors.append(f"Header: Unresolved image_asset_id '{site.header.image_asset_id}'")

        # 2. Home sections
        for sec in site.sections:
            _resolve_section(sec)

        # 3. Pages & Subpages
        def _resolve_page(page: PageConfig):
            if page.header and page.header.image_asset_id and not page.header.image:
                path = self.get_resolved_path(page.header.image_asset_id)
                if path:
                    page.header.image = path
                else:
                    errors.append(f"Page '{page.name}' Header: Unresolved image_asset_id '{page.header.image_asset_id}'")

            for sec in page.sections:
                _resolve_section(sec)

            for sub in page.subpages:
                _resolve_page(sub)

        for page in site.pages:
            _resolve_page(page)

        return site, errors
