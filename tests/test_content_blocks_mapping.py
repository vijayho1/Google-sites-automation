"""
Tests for Semantic Content Block Layouts
"""

import pytest
from models.elements import ContentBlockElement, ContentBlockItem
from models.enums import ContentBlockLayout


def test_content_block_layouts():
    # Layout 1: Single image + caption
    cb1 = ContentBlockElement(
        layout=ContentBlockLayout.IMAGE_CAPTION,
        heading="System Overview",
        body="High-level architecture description",
        asset_id="arch_hero",
    )
    assert cb1.layout == ContentBlockLayout.IMAGE_CAPTION
    assert cb1.heading == "System Overview"

    # Layout 2: Two column
    cb2 = ContentBlockElement(
        layout=ContentBlockLayout.TWO_COLUMN_IMAGE_CAPTION,
        items=[
            ContentBlockItem(heading="Col 1", body="Desc 1", asset_id="img_1"),
            ContentBlockItem(heading="Col 2", body="Desc 2", asset_id="img_2"),
        ],
    )
    assert len(cb2.items) == 2

    # Layout 3: Three images
    cb3 = ContentBlockElement(
        layout=ContentBlockLayout.THREE_IMAGES,
        items=[
            ContentBlockItem(asset_id="img_a"),
            ContentBlockItem(asset_id="img_b"),
            ContentBlockItem(asset_id="img_c"),
        ],
    )
    assert len(cb3.items) == 3

    # Layout 6: Four column
    cb6 = ContentBlockElement(
        layout=ContentBlockLayout.FOUR_COLUMN_IMAGE_CAPTION,
        items=[
            ContentBlockItem(heading=f"Item {i}", body=f"Body {i}", asset_id=f"thumb_{i}")
            for i in range(4)
        ],
    )
    assert len(cb6.items) == 4
