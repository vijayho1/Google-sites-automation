"""
Google Sites Automation - Assets Package
"""

from assets.manager import AssetManager
from assets.providers.base import AssetProvider

__all__ = [
    "AssetManager",
    "AssetProvider",
]
