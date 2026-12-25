"""
Google Sites Automation - Site Hierarchy Models
===============================================
Pydantic models for Theme, Header, Section, Page, Footer, and SiteDefinition.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, model_validator

from models.enums import (
    ThemeName,
    ThemeFontStyle,
    HeaderType,
    SectionShade,
)
from models.elements import AnyElement


class ThemeConfig(BaseModel):
    name: ThemeName = Field(default=ThemeName.VISION, description="Built-in theme preset")
    color_index: Optional[int] = Field(default=None, ge=0, le=5, description="Palette color index (0-4)")
    custom_hex: Optional[str] = Field(default=None, description="Custom hex color code (e.g. '#3b82f6')")
    color_name: Optional[str] = Field(default=None, description="Color name preset")
    font_style: Optional[ThemeFontStyle] = Field(default=None, description="Typography font style preset")


class HeaderConfig(BaseModel):
    title: str = Field(description="Page or banner title text")
    type: HeaderType = Field(default=HeaderType.BANNER, description="Header banner format")
    image: Optional[str] = Field(default=None, description="Local path to banner background image")
    image_asset_id: Optional[str] = Field(default=None, description="Asset ID for banner image")


class SectionConfig(BaseModel):
    name: Optional[str] = Field(default=None, description="Human-readable section identifier")
    shade: SectionShade = Field(default=SectionShade.STYLE_1, description="Section background shade")
    style: Optional[SectionShade] = Field(default=None, description="Legacy alias for section shade")
    image_path: Optional[str] = Field(default=None, description="Background image path for section")
    image_asset_id: Optional[str] = Field(default=None, description="Asset ID for background image")
    elements: List[AnyElement] = Field(default_factory=list, description="Ordered list of elements in this section")

    @model_validator(mode="after")
    def sync_style_and_shade(self):
        # Backward compatibility: if style was provided instead of shade
        if self.style and self.shade == SectionShade.STYLE_1 and self.style != SectionShade.STYLE_1:
            self.shade = self.style
        return self


class PageConfig(BaseModel):
    name: str = Field(description="Page title in navigation hierarchy")
    header: Optional[HeaderConfig] = Field(default=None, description="Header configuration for this page")
    sections: List[SectionConfig] = Field(default_factory=list, description="Sections on this page")
    subpages: List["PageConfig"] = Field(default_factory=list, description="Nested subpages under this page")


class FooterConfig(BaseModel):
    text: str = Field(description="Global footer copyright/information text")
    style: SectionShade = Field(default=SectionShade.STYLE_3, description="Footer background shade")


class SiteDefinition(BaseModel):
    """
    Top-level declarative definition of a complete Google Site.
    """
    site_name: str = Field(description="Site branding title displayed top-left")
    theme: Optional[ThemeConfig] = Field(default=None, description="Global theme styling")
    header: Optional[HeaderConfig] = Field(default=None, description="Home page header banner")
    sections: List[SectionConfig] = Field(default_factory=list, description="Sections on the home page")
    pages: List[PageConfig] = Field(default_factory=list, description="Multi-page hierarchy")
    footer: Optional[FooterConfig] = Field(default=None, description="Global site footer")

    @model_validator(mode="before")
    @classmethod
    def handle_legacy_home_page(cls, data: dict):
        if isinstance(data, dict):
            # Backward compatibility: if home_page is defined instead of top-level sections
            if "home_page" in data and "sections" not in data:
                data["sections"] = data.get("home_page", {}).get("sections", [])
        return data


# Resolve recursive PageConfig reference for subpages
PageConfig.model_rebuild()
