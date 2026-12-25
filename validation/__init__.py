"""
Google Sites Automation - Validation Package
"""

from validation.validator import (
    ValidationErrorDetail,
    ValidationResult,
    validate_site_definition,
    validate_site_file,
)

__all__ = [
    "ValidationErrorDetail",
    "ValidationResult",
    "validate_site_definition",
    "validate_site_file",
]
