"""
Google Sites Automation - Element Models
========================================
Pydantic models for all supported canvas elements.
"""

from typing import List, Optional, Union, Literal, Annotated
from pydantic import BaseModel, Field, model_validator

from models.enums import (
    ElementType,
    ButtonStyle,
    ImageAspectRatio,
    SocialShape,
    SocialSize,
    SocialStyle,
    ContentBlockLayout,
)


class FormattingRule(BaseModel):
    phrase: str = Field(description="Exact substring to format within the text box")
    bold: bool = Field(default=False, description="Apply bold styling")
    italic: bool = Field(default=False, description="Apply italic styling")
    underline: bool = Field(default=False, description="Apply underline styling")
    font: Optional[str] = Field(default=None, description="Font family name (e.g. 'Roboto')")
    size: Optional[int] = Field(default=None, description="Font size in points")
    color: Optional[str] = Field(default=None, description="Color name or hex code")


class TextElement(BaseModel):
    type: Literal["text"] = "text"
    text: str = Field(description="Full text content to insert")
    formatting: List[FormattingRule] = Field(default_factory=list, description="List of substring formatting rules")


class ButtonElement(BaseModel):
    type: Literal["button"] = "button"
    name: str = Field(description="Button display label")
    link: str = Field(description="Target destination URL")
    style: ButtonStyle = Field(default=ButtonStyle.FILLED, description="Button visual style")


class EmbedCodeElement(BaseModel):
    type: Literal["embed_code"] = "embed_code"
    code: str = Field(description="Raw HTML, CSS, or JS code snippet")
    height: int = Field(default=180, description="Target pixel height for embed tile")


class EmbedUrlElement(BaseModel):
    type: Literal["embed_url"] = "embed_url"
    url: str = Field(description="Target URL to embed")
    whole_page: bool = Field(default=True, description="Whether to embed whole page or preview")


class EmbedElement(BaseModel):
    """Generic embed element supporting either code or url."""
    type: Literal["embed"] = "embed"
    code: Optional[str] = Field(default=None, description="Raw HTML, CSS, or JS code snippet")
    url: Optional[str] = Field(default=None, description="Target URL to embed")
    height: int = Field(default=180, description="Target pixel height for embed tile")
    whole_page: bool = Field(default=True, description="Whether to embed whole page or preview")

    @model_validator(mode="after")
    def check_code_or_url(self):
        if not self.code and not self.url:
            raise ValueError("Embed element requires either 'code' or 'url'.")
        return self


class ImageElement(BaseModel):
    type: Literal["image"] = "image"
    asset_id: Optional[str] = Field(default=None, description="Semantic asset identifier resolved by AssetManager")
    path: Optional[str] = Field(default=None, description="Local filesystem path to image (legacy/resolved)")
    aspect_ratio: ImageAspectRatio = Field(default=ImageAspectRatio.UNCROP, description="Aspect ratio mode")
    uncrop: bool = Field(default=True, description="Legacy flag for uncropping image")
    alt: Optional[str] = Field(default=None, description="Alternative text for accessibility and SEO")
    caption: Optional[str] = Field(default=None, description="Optional caption displayed under image")
    link: Optional[str] = Field(default=None, description="Optional hyperlink when image is clicked")

    @model_validator(mode="after")
    def check_asset_or_path(self):
        if not self.asset_id and not self.path:
            raise ValueError("Image element requires either 'asset_id' or 'path'.")
        return self


class SideBySideTextElement(BaseModel):
    type: Literal["side_by_side_text", "two_column_text"] = "side_by_side_text"
    left_text: str = Field(description="Text for the left column")
    right_text: str = Field(description="Text for the right column")
    heading_left: Optional[str] = Field(default=None, description="Optional heading for the left column")
    heading_right: Optional[str] = Field(default=None, description="Optional heading for the right column")


class CollapsibleElement(BaseModel):
    type: Literal["collapsible"] = "collapsible"
    title: str = Field(description="Heading text visible on the collapsible group")
    content: str = Field(description="Body text expanded inside the collapsible group")


class TOCElement(BaseModel):
    type: Literal["table_of_contents"] = "table_of_contents"


class SocialLinksElement(BaseModel):
    type: Literal["social_links"] = "social_links"
    links: List[str] = Field(description="List of profile or external social URLs")
    size: SocialSize = Field(default=SocialSize.MEDIUM, description="Icon size")
    shape: SocialShape = Field(default=SocialShape.CIRCLE, description="Icon shape")
    style: SocialStyle = Field(default=SocialStyle.OUTLINE, description="Icon visual style")


class DividerElement(BaseModel):
    type: Literal["divider"] = "divider"


class SpacerElement(BaseModel):
    type: Literal["spacer"] = "spacer"
    height: int = Field(default=40, description="Spacer height in pixels")


class YouTubeElement(BaseModel):
    type: Literal["youtube"] = "youtube"
    url: str = Field(description="YouTube video URL or search query")


class MapElement(BaseModel):
    type: Literal["map"] = "map"
    query: str = Field(description="Location search query (address, city, landmark)")


class ImageCarouselElement(BaseModel):
    type: Literal["image_carousel"] = "image_carousel"
    images: List[str] = Field(description="List of image paths or asset IDs")
    auto_start: bool = Field(default=True, description="Automatically cycle images")
    speed: str = Field(default="medium", description="Transition speed: slow, medium, fast")
    show_dots: bool = Field(default=True, description="Show pagination dots")


class ContentBlockItem(BaseModel):
    heading: Optional[str] = Field(default=None, description="Heading text for this block item")
    body: Optional[str] = Field(default=None, description="Body text for this block item")
    asset_id: Optional[str] = Field(default=None, description="Asset ID for the image in this item")
    image_path: Optional[str] = Field(default=None, description="Resolved or local image path")


class ContentBlockElement(BaseModel):
    """
    Semantic Google Sites Content Block layout element.
    Maps cleanly to layouts 1 through 6 in content_blocks.py.
    """
    type: Literal["content_block"] = "content_block"
    layout: ContentBlockLayout = Field(description="Layout archetype (1-6)")
    items: List[ContentBlockItem] = Field(default_factory=list, description="Items contained in the layout columns")
    # Convenience fields for layout 1 (single image + caption)
    heading: Optional[str] = Field(default=None, description="Shortcut heading for layout_1")
    body: Optional[str] = Field(default=None, description="Shortcut body for layout_1")
    asset_id: Optional[str] = Field(default=None, description="Shortcut image asset_id for layout_1")
    image_path: Optional[str] = Field(default=None, description="Shortcut image path for layout_1")


# Discriminated union of all possible elements
AnyElement = Annotated[
    Union[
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
        ContentBlockElement,
    ],
    Field(discriminator="type")
]
