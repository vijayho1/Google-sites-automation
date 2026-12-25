"""
Google Sites Automation Models Package
======================================
Unified exports for data models, enums, elements, and assets.
"""

from models.enums import (
    ThemeName,
    ThemeFontStyle,
    HeaderType,
    ButtonStyle,
    SectionShade,
    ElementType,
    ContentBlockLayout,
    ImageAspectRatio,
    SocialShape,
    SocialSize,
    SocialStyle,
    AssetKind,
    AssetStatus,
    ChartType,
    GraphType,
)

from models.elements import (
    FormattingRule,
    TextElement,
    ButtonElement,
    EmbedCodeElement,
    EmbedUrlElement,
    EmbedElement,
    ImageElement,
    SideBySideTextElement,
    CollapsibleElement,
    TOCElement,
    SocialLinksElement,
    DividerElement,
    SpacerElement,
    YouTubeElement,
    MapElement,
    ImageCarouselElement,
    ContentBlockItem,
    ContentBlockElement,
    AnyElement,
)

from models.site import (
    ThemeConfig,
    HeaderConfig,
    SectionConfig,
    PageConfig,
    FooterConfig,
    SiteDefinition,
)

from models.assets import (
    AssetRequest,
    AssetResult,
    Asset,
    AssetManifest,
)

__all__ = [
    # Enums
    "ThemeName",
    "ThemeFontStyle",
    "HeaderType",
    "ButtonStyle",
    "SectionShade",
    "ElementType",
    "ContentBlockLayout",
    "ImageAspectRatio",
    "SocialShape",
    "SocialSize",
    "SocialStyle",
    "AssetKind",
    "AssetStatus",
    "ChartType",
    "GraphType",
    # Elements
    "FormattingRule",
    "TextElement",
    "ButtonElement",
    "EmbedCodeElement",
    "EmbedUrlElement",
    "EmbedElement",
    "ImageElement",
    "SideBySideTextElement",
    "CollapsibleElement",
    "TOCElement",
    "SocialLinksElement",
    "DividerElement",
    "SpacerElement",
    "YouTubeElement",
    "MapElement",
    "ImageCarouselElement",
    "ContentBlockItem",
    "ContentBlockElement",
    "AnyElement",
    # Site
    "ThemeConfig",
    "HeaderConfig",
    "SectionConfig",
    "PageConfig",
    "FooterConfig",
    "SiteDefinition",
    # Assets
    "AssetRequest",
    "AssetResult",
    "Asset",
    "AssetManifest",
]
