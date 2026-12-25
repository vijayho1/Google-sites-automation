"""
Tests for Validation Layer
"""

import pytest
from validation.validator import validate_site_definition, validate_site_file


def test_validation_success():
    valid_dict = {
        "site_name": "Valid Portal",
        "theme": {"name": "vision", "color_index": 0},
        "header": {"title": "Portal Header", "type": "banner"},
        "sections": [
            {
                "name": "hero",
                "shade": "style_1",
                "elements": [
                    {"type": "text", "text": "Hello World"},
                    {"type": "button", "name": "Go", "link": "https://google.com"},
                ],
            }
        ],
    }
    result = validate_site_definition(valid_dict)
    assert result.valid is True
    assert result.site_definition is not None
    assert len(result.errors) == 0


def test_validation_failure_with_paths():
    invalid_dict = {
        "site_name": "Invalid Portal",
        "theme": {"name": "unsupported_theme"},
        "sections": [
            {
                "elements": [
                    {"type": "button", "name": "Incomplete"}  # missing 'link'
                ]
            }
        ],
    }
    result = validate_site_definition(invalid_dict)
    assert result.valid is False
    assert len(result.errors) >= 2

    # Check error paths
    error_paths = [e.path for e in result.errors]
    assert any("theme.name" in p for p in error_paths)
    assert any("sections[0].elements[0]" in p for p in error_paths)


def test_validation_invalid_json():
    result = validate_site_definition("{invalid json syntax")
    assert result.valid is False
    assert any(e.error_type == "json_decode_error" for e in result.errors)


def test_twsl_site_validation():
    result = validate_site_file("digital_electronics_twsl_site.json")
    assert result.valid is True
    assert result.site_definition.site_name == "Digital Electronics | TWSL Lab"
    assert len(result.site_definition.sections) == 6

