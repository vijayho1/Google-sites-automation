"""
Tests for Pydantic Models & Schemas
"""

import pytest
from pydantic import ValidationError

from models.site import SiteDefinition, ThemeConfig, HeaderConfig, SectionConfig
from models.elements import (
    TextElement,
    ButtonElement,
    ImageElement,
    EmbedCodeElement,
    CollapsibleElement,
    ContentBlockElement,
)
from models.enums import ThemeName, ButtonStyle, SectionShade, ContentBlockLayout


def test_valid_site_definition():
    site = SiteDefinition(
        site_name="Test Site",
        theme=ThemeConfig(name=ThemeName.VISION),
        header=HeaderConfig(title="Test Header"),
        sections=[
            SectionConfig(
                name="hero",
                shade=SectionShade.STYLE_1,
                elements=[
                    TextElement(text="Welcome to Test Site"),
                    ButtonElement(name="Click Me", link="https://example.com", style=ButtonStyle.FILLED),
                ],
            )
        ],
    )
    assert site.site_name == "Test Site"
    assert len(site.sections) == 1
    assert site.sections[0].elements[0].type == "text"


def test_invalid_theme_enum():
    with pytest.raises(ValidationError):
        ThemeConfig(name="non_existent_theme")


def test_missing_required_field_in_button():
    with pytest.raises(ValidationError):
        # Missing 'link'
        ButtonElement(name="Click Me")


def test_image_element_requires_asset_or_path():
    # Valid with path
    img1 = ImageElement(path="test.png")
    assert img1.path == "test.png"

    # Valid with asset_id
    img2 = ImageElement(asset_id="hero_img")
    assert img2.asset_id == "hero_img"

    # Invalid with neither
    with pytest.raises(ValidationError):
        ImageElement()


def test_content_block_semantic_layout():
    cb = ContentBlockElement(
        layout=ContentBlockLayout.IMAGE_CAPTION,
        heading="Featured Project",
        body="Detailed project description",
        asset_id="project_thumb",
    )
    assert cb.type == "content_block"
    assert cb.layout == ContentBlockLayout.IMAGE_CAPTION
    assert cb.asset_id == "project_thumb"
