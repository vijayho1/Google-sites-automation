"""
Tests for Backward Compatibility with Existing Site JSON Files
"""

import pytest
from pathlib import Path
from validation.validator import validate_site_file, validate_site_definition


def test_portfolio_json_backward_compatibility():
    portfolio_path = Path("portfolio.json")
    assert portfolio_path.exists()

    result = validate_site_file(portfolio_path)
    assert result.valid is True
    assert result.site_definition is not None
    assert result.site_definition.site_name == "Alex Mercer | Portfolio"
    assert len(result.site_definition.sections) == 4

    # Verify section shade mapping from style
    for sec in result.site_definition.sections:
        assert sec.shade in ["style_1", "style_2", "style_3"]


def test_maths540_variant_modern_backward_compatibility():
    maths_path = Path("maths540_variant_modern.json")
    assert maths_path.exists()

    result = validate_site_file(maths_path)
    assert result.valid is True
    assert result.site_definition is not None
    assert result.site_definition.site_name == "Vijay Hiremath | Linear Algebra"
    assert len(result.site_definition.sections) == 4
    assert len(result.site_definition.pages) == 2

    # Check subpages
    chapters_page = result.site_definition.pages[0]
    assert chapters_page.name == "Chapters"
    assert len(chapters_page.subpages) == 3


def test_legacy_home_page_wrapper():
    legacy_dict = {
        "site_name": "Legacy Site",
        "home_page": {
            "sections": [
                {
                    "name": "hero",
                    "style": "style_2",
                    "elements": [{"type": "text", "text": "Legacy intro"}]
                }
            ]
        }
    }
    result = validate_site_definition(legacy_dict)
    assert result.valid is True
    assert len(result.site_definition.sections) == 1
    assert result.site_definition.sections[0].shade == "style_2"
