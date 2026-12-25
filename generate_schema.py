"""
Schema Generator
================
Generates strict JSON Schema from Pydantic SiteDefinition model.
Single source of truth: models/site.py -> site_schema.json.
"""

import json
import os
from models.site import SiteDefinition


def generate_json_schema(output_path: str = "site_schema.json"):
    schema = SiteDefinition.model_json_schema()
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["title"] = "GoogleSitesAutomationSchema"
    schema["description"] = "Universal declarative strict schema for generating complete, multi-page Google Sites with AI"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)

    print(f"✅ Generated strict JSON Schema at: {output_path}")
    return schema


if __name__ == "__main__":
    generate_json_schema()
