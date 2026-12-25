"""
Google Sites Automation - Enumerations
======================================
Strict enums reflecting Google Sites WYSIWYG editor capabilities.
"""

from enum import Enum


class ThemeName(str, Enum):
    SIMPLE = "simple"
    ARISTOTLE = "aristotle"
    DIPLOMAT = "diplomat"
    VISION = "vision"
    LEVEL = "level"
    IMPRESSION = "impression"


class ThemeFontStyle(str, Enum):
    CLASSIC = "classic"
    LIGHT = "light"
    HEAVY = "heavy"
    MODERN = "modern"
    BOLD = "bold"
    CAPITALS = "capitals"


class HeaderType(str, Enum):
    BANNER = "banner"
    COVER = "cover"
    LARGE_BANNER = "large_banner"
    LARGE = "large"
    TITLE_ONLY = "title_only"


class ButtonStyle(str, Enum):
    FILLED = "filled"
    OUTLINED = "outlined"
    TEXT = "text"


class SectionShade(str, Enum):
    STYLE_1 = "style_1"
    STYLE_2 = "style_2"
    STYLE_3 = "style_3"
    REGULAR = "regular"
    DEFAULT = "default"
    NONE = "none"


class ElementType(str, Enum):
    TEXT = "text"
    BUTTON = "button"
    EMBED_CODE = "embed_code"
    EMBED_URL = "embed_url"
    EMBED = "embed"
    IMAGE = "image"
    SIDE_BY_SIDE_TEXT = "side_by_side_text"
    TWO_COLUMN_TEXT = "two_column_text"
    COLLAPSIBLE = "collapsible"
    TABLE_OF_CONTENTS = "table_of_contents"
    SOCIAL_LINKS = "social_links"
    DIVIDER = "divider"
    SPACER = "spacer"
    YOUTUBE = "youtube"
    MAP = "map"
    IMAGE_CAROUSEL = "image_carousel"
    CONTENT_BLOCK = "content_block"


class ContentBlockLayout(str, Enum):
    IMAGE_CAPTION = "image_caption"
    TWO_COLUMN_IMAGE_CAPTION = "two_column_image_caption"
    THREE_IMAGES = "three_images"
    THREE_COLUMN_IMAGE_CAPTION = "three_column_image_caption"
    TWO_COLUMN_IMAGE_SIDE_CAPTION = "two_column_image_side_caption"
    FOUR_COLUMN_IMAGE_CAPTION = "four_column_image_caption"


class ImageAspectRatio(str, Enum):
    UNCROP = "uncrop"
    FIT = "fit"
    ORIGINAL = "original"


class SocialShape(str, Enum):
    CIRCLE = "circle"
    SQUARE = "square"


class SocialSize(str, Enum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


class SocialStyle(str, Enum):
    COLOR = "color"
    OUTLINE = "outline"
    SOLID = "solid"
    BLACK = "black"


class AssetKind(str, Enum):
    WEB_IMAGE = "web_image"
    GENERATED_IMAGE = "generated_image"
    CHART = "chart"
    GRAPH = "graph"
    CIRCUIT = "circuit"
    DIAGRAM = "diagram"
    CODE_SNIPPET = "code_snippet"
    SCREENSHOT = "screenshot"
    DOCUMENT_SNAPSHOT = "document_snapshot"


class AssetStatus(str, Enum):
    REQUESTED = "requested"
    GENERATING = "generating"
    RESOLVED = "resolved"
    VALIDATED = "validated"
    READY = "ready"
    FAILED = "failed"


class ChartType(str, Enum):
    LINE = "line"
    BAR = "bar"
    PIE = "pie"
    SCATTER = "scatter"
    HORIZONTAL_BAR = "horizontal_bar"


class GraphType(str, Enum):
    FUNCTION = "function"
    PARAMETRIC = "parametric"
    DATA_POINTS = "data_points"
