#!/usr/bin/env python3
"""
Site Definition Validation CLI
==============================
Validates a Google Sites JSON specification against the strict Pydantic model.

Usage:
    python validate_site.py portfolio.json
    python validate_site.py path/to/site.json
"""

import sys
import os
import argparse
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from validation.validator import validate_site_file


def main():
    parser = argparse.ArgumentParser(description="Validate a Google Sites JSON definition against the formal schema.")
    parser.add_argument("file", type=str, help="Path to the JSON file to validate")
    parser.add_argument("--json-output", action="store_true", help="Output validation results as machine-readable JSON")
    args = parser.parse_args()

    filepath = Path(args.file)
    if not filepath.exists():
        print(f"❌ Error: File '{args.file}' not found.")
        sys.exit(1)

    result = validate_site_file(filepath)

    if args.json_output:
        import json
        output = {
            "valid": result.valid,
            "errors": [err.to_dict() for err in result.errors],
            "warnings": result.warnings,
        }
        print(json.dumps(output, indent=2))
    else:
        print(result.format_report())

    sys.exit(0 if result.valid else 1)


if __name__ == "__main__":
    main()
