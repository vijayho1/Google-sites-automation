"""
Google Sites Automation - Asset Models
======================================
Data structures for semantic asset requests, manifests, and lifecycle tracking.
"""

from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field

from models.enums import AssetKind, AssetStatus


class AssetRequest(BaseModel):
    """A semantic request for an asset created during AI site planning."""
    id: str = Field(description="Unique, stable semantic asset identifier (e.g. 'hero_image')")
    kind: AssetKind = Field(description="Category of asset requested")
    purpose: Optional[str] = Field(default=None, description="Human/AI context describing intended usage")
    spec: Dict[str, Any] = Field(default_factory=dict, description="Detailed parameters (query, code, data, expression)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Custom metadata or attribution")


class AssetResult(BaseModel):
    """The result returned by an AssetProvider after generating or acquiring an asset."""
    id: str = Field(description="Identifier matching the AssetRequest")
    status: AssetStatus = Field(description="Status of the resolution")
    path: Optional[str] = Field(default=None, description="Local filesystem path to the acquired/generated asset")
    error: Optional[str] = Field(default=None, description="Error message if resolution failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Result metadata (e.g. size, mime_type, source URL)")


class Asset(BaseModel):
    """Represents a tracked asset in the AssetManifest."""
    id: str = Field(description="Unique asset identifier")
    kind: AssetKind = Field(description="Category of the asset")
    status: AssetStatus = Field(default=AssetStatus.REQUESTED, description="Current lifecycle state")
    path: Optional[str] = Field(default=None, description="Local filesystem path if resolved")
    spec: Dict[str, Any] = Field(default_factory=dict, description="Original specification")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Attribution and metadata")


class AssetManifest(BaseModel):
    """A collection of all assets planned, acquired, or generated for a site."""
    assets: List[Asset] = Field(default_factory=list, description="List of tracked assets")

    def get_asset(self, asset_id: str) -> Optional[Asset]:
        for a in self.assets:
            if a.id == asset_id:
                return a
        return None

    def add_asset(self, asset: Asset) -> None:
        # Update existing or append
        existing = self.get_asset(asset.id)
        if existing:
            self.assets.remove(existing)
        self.assets.append(asset)

    def get_resolved_path(self, asset_id: str) -> Optional[str]:
        asset = self.get_asset(asset_id)
        if asset and asset.status in (AssetStatus.RESOLVED, AssetStatus.READY) and asset.path:
            return asset.path
        return None
