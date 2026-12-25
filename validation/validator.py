"""
Google Sites Automation - Validation Layer
==========================================
Strict validation engine for site definitions.
Provides programmatic API and detailed error reporting with JSON-path resolution.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from pydantic import ValidationError

from models.site import SiteDefinition


class ValidationErrorDetail:
    def __init__(self, path: str, message: str, error_type: str, input_value: Any = None):
        self.path = path
        self.message = message
        self.error_type = error_type
        self.input_value = input_value

    def to_dict(self) -> Dict[str, Any]:
        return {
            "path": self.path,
            "message": self.message,
            "type": self.error_type,
            "input": self.input_value,
        }

    def __str__(self) -> str:
        return f"[{self.path}] {self.message}"


class ValidationResult:
    def __init__(
        self,
        valid: bool,
        site_definition: Optional[SiteDefinition] = None,
        errors: Optional[List[ValidationErrorDetail]] = None,
        warnings: Optional[List[str]] = None,
    ):
        self.valid = valid
        self.site_definition = site_definition
        self.errors = errors or []
        self.warnings = warnings or []

    def format_report(self) -> str:
        lines = []
        if self.valid:
            lines.append("✅ Validation Succeeded: Site definition is valid and conformant.")
            if self.site_definition:
                lines.append(f"   Site Name: {self.site_definition.site_name}")
                lines.append(f"   Home Sections: {len(self.site_definition.sections)}")
                lines.append(f"   Pages: {len(self.site_definition.pages)}")
        else:
            lines.append("❌ Validation Failed: Site definition contains errors:")
            for err in self.errors:
                lines.append(f"   • {err.path}: {err.message}")

        if self.warnings:
            lines.append("⚠️ Warnings:")
            for warn in self.warnings:
                lines.append(f"   • {warn}")

        return "\n".join(lines)


def _format_loc(loc_tuple: tuple) -> str:
    """Format Pydantic location tuple into clean dot-bracket notation (e.g. sections[0].elements[1])."""
    parts = []
    for item in loc_tuple:
        if isinstance(item, int):
            parts.append(f"[{item}]")
        else:
            if parts and not parts[-1].endswith("]"):
                parts.append(f".{item}")
            elif parts and parts[-1].endswith("]"):
                parts.append(f".{item}")
            else:
                parts.append(str(item))
    return "".join(parts)


def validate_site_definition(data: Union[dict, str, Path]) -> ValidationResult:
    """
    Validate a raw dictionary, JSON string, or file path against the strict SiteDefinition model.
    """
    raw_dict: dict = {}

    if isinstance(data, (str, Path)):
        # Check if it's a file path
        path_obj = Path(data)
        if path_obj.exists() and path_obj.is_file():
            try:
                with open(path_obj, "r", encoding="utf-8") as f:
                    raw_dict = json.load(f)
            except json.JSONDecodeError as jde:
                return ValidationResult(
                    valid=False,
                    errors=[ValidationErrorDetail(path="<file>", message=f"Invalid JSON syntax: {jde}", error_type="json_decode_error")],
                )
        else:
            # Assume it's a JSON string
            try:
                raw_dict = json.loads(str(data))
            except json.JSONDecodeError as jde:
                return ValidationResult(
                    valid=False,
                    errors=[ValidationErrorDetail(path="<root>", message=f"Invalid JSON string: {jde}", error_type="json_decode_error")],
                )
    elif isinstance(data, dict):
        raw_dict = data
    else:
        return ValidationResult(
            valid=False,
            errors=[ValidationErrorDetail(path="<root>", message=f"Expected dict or JSON string/path, got {type(data)}", error_type="type_error")],
        )

    errors: List[ValidationErrorDetail] = []
    warnings: List[str] = []

    try:
        site_def = SiteDefinition.model_validate(raw_dict)
    except ValidationError as ve:
        for err in ve.errors():
            loc_str = _format_loc(err.get("loc", ()))
            msg = err.get("msg", "Validation error")
            err_type = err.get("type", "value_error")
            input_val = err.get("input")
            errors.append(ValidationErrorDetail(path=loc_str, message=msg, error_type=err_type, input_value=input_val))
        return ValidationResult(valid=False, errors=errors, warnings=warnings)

    # Semantic validations
    page_names = set()
    for page in site_def.pages:
        if page.name in page_names:
            warnings.append(f"Duplicate top-level page name detected: '{page.name}'.")
        page_names.add(page.name)

        subpage_names = set()
        for subpage in page.subpages:
            if subpage.name in subpage_names:
                warnings.append(f"Duplicate subpage name under '{page.name}': '{subpage.name}'.")
            subpage_names.add(subpage.name)

    return ValidationResult(valid=True, site_definition=site_def, warnings=warnings)


def validate_site_file(filepath: Union[str, Path]) -> ValidationResult:
    """Convenience function to validate a JSON file on disk."""
    return validate_site_definition(filepath)
