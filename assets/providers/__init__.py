"""
Google Sites Automation - Asset Providers Package
"""

from assets.providers.base import AssetProvider
from assets.providers.chart import ChartProvider
from assets.providers.graph import GraphProvider
from assets.providers.tinkercad import TinkercadProvider
from assets.providers.code import CodeSnippetProvider
from assets.providers.circuit import CircuitProvider
from assets.providers.diagram import DiagramProvider
from assets.providers.web_image import WebImageProvider

__all__ = [
    "AssetProvider",
    "ChartProvider",
    "GraphProvider",
    "TinkercadProvider",
    "CodeSnippetProvider",
    "CircuitProvider",
    "DiagramProvider",
    "WebImageProvider",
]
