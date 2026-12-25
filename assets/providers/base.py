"""
Google Sites Automation - Base Asset Provider
==============================================
Abstract base class for all asset generation/acquisition providers.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, AssetResult


class AssetProvider(ABC):
    """Abstract base class for asset providers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name."""
        pass

    @abstractmethod
    def can_handle(self, kind: AssetKind) -> bool:
        """Return True if this provider can handle the given asset kind."""
        pass

    @abstractmethod
    def resolve(self, request: AssetRequest, output_dir: Path) -> AssetResult:
        """
        Generate, fetch, or resolve the requested asset into output_dir.
        Returns an AssetResult with status, local path, and metadata.
        """
        pass
