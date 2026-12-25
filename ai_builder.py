#!/usr/bin/env python3
"""
AI Site Builder CLI
===================
Transforms user prompt + source materials (PDF, Markdown, TXT) into a complete,
styled Google Site through a disciplined multi-stage pipeline:

Pipeline:
  USER PROMPT + SOURCE MATERIAL
  → AI CONTENT ANALYSIS (ai/analyzer.py)
  → AI SITE PLANNING (ai/planner.py)
  → ASSET GENERATION (GraphProvider / ChartProvider / TinkercadProvider)
  → ASSET RESOLUTION & STRICT VALIDATION (validation/validator.py)
  → DETERMINISTIC SITE BUILDER (renderer/builder.py)
  → PLAYWRIGHT
  → GOOGLE SITES

Usage:
  python ai_builder.py --prompt "Create an educational website" --source project.pdf --dry-run
  python ai_builder.py --prompt "Portfolio for AI Engineer" --output-json my_portfolio.json
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import List

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai.analyzer import ContentAnalyzer
from ai.planner import SitePlanner
from assets.manager import AssetManager
from validation.validator import validate_site_definition
from renderer.builder import build_site_from_json, open_google_sites

BROWSER_DATA_DIR = "browser-data"


def main():
    parser = argparse.ArgumentParser(
        description="Generate a complete Google Site from a prompt and source material using the AI pipeline."
    )
    parser.add_argument(
        "--prompt",
        type=str,
        required=True,
        help="High-level user prompt describing site intent, style, and requirements."
    )
    parser.add_argument(
        "--source",
        type=str,
        nargs="*",
        default=[],
        help="One or more source files (PDF, Markdown, TXT) or raw strings containing project material."
    )
    parser.add_argument(
        "--output-json",
        type=str,
        default="generated_site.json",
        help="Path where the final validated SiteDefinition JSON will be saved (default: generated_site.json)."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Execute analysis, planning, asset generation, and validation WITHOUT launching Playwright browser."
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser in headless mode during actual rendering (default: visible GUI window)."
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default=BROWSER_DATA_DIR,
        help="Playwright user data directory (default: browser-data)."
    )
    args = parser.parse_args()

    print("\n" + "=" * 75)
    print("🤖 GOOGLE SITES AI BUILDER PIPELINE")
    print(f"   Prompt: '{args.prompt}'")
    print(f"   Sources: {len(args.source)} item(s)")
    print(f"   Mode: {'DRY RUN (No browser)' if args.dry_run else 'LIVE RENDER (Playwright)'}")
    print("=" * 75)

    # --------------------------------------------------------------------------
    # STAGE 1: AI CONTENT ANALYSIS
    # --------------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("🔍 STAGE 1: AI CONTENT ANALYSIS")
    print("-" * 60)
    analyzer = ContentAnalyzer()
    understanding = analyzer.analyze(prompt=args.prompt, sources=args.source)

    print(f"   • Purpose: {understanding.purpose}")
    print(f"   • Target Audience: {understanding.audience}")
    print(f"   • Theme Selection: {understanding.recommended_theme}")
    print(f"   • Navigation Pages: {', '.join(understanding.suggested_pages)}")
    print(f"   • Planned Math Graphs: {len(understanding.planned_graphs)}")
    print(f"   • Planned Data Charts: {len(understanding.planned_charts)}")
    print(f"   • Planned Tinkercad Circuits: {len(understanding.planned_circuits)}")

    if understanding.circuit_warnings:
        print("\n⚠️ Circuit Design Warnings:")
        for w in understanding.circuit_warnings:
            print(f"   • {w}")

    # --------------------------------------------------------------------------
    # STAGE 2: AI SITE PLANNING
    # --------------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("📐 STAGE 2: AI SITE PLANNING")
    print("-" * 60)
    planner = SitePlanner()
    site_def, asset_requests = planner.plan_site(understanding)
    print(f"   • Generated Site Title: '{site_def.site_name}'")
    print(f"   • Home Page Sections: {len(site_def.sections)}")
    print(f"   • Site Pages: {len(site_def.pages)}")
    print(f"   • Total Planned Assets: {len(asset_requests)}")

    # --------------------------------------------------------------------------
    # STAGE 3: ASSET GENERATION (Graphs, Charts, Tinkercad Circuits)
    # --------------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("🎨 STAGE 3: ASSET GENERATION & ACQUISITION")
    print("-" * 60)
    asset_mgr = AssetManager()

    for req in asset_requests:
        print(f"   👉 Generating {req.kind.value.upper()}: '{req.id}'...")
        res = asset_mgr.request_asset(req)
        if res.status.value == "ready" or (res.status.value == "resolved" and res.path):
            print(f"      ✅ Success -> {res.path}")
            if "source_spec" in res.metadata:
                print(f"         (Tinkercad Spec: {res.metadata['source_spec']})")
        else:
            print(f"      ❌ Failed -> {res.error}")

    # Resolve asset IDs in SiteDefinition to local filesystem paths
    site_def, asset_errors = asset_mgr.resolve_site_assets(site_def)
    if asset_errors:
        print("\n⚠️ Unresolved Asset Notices:")
        for err in asset_errors:
            print(f"   • {err}")

    # --------------------------------------------------------------------------
    # STAGE 4: STRICT VALIDATION & JSON EXPORT
    # --------------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("🛡️ STAGE 4: STRICT VALIDATION & EXPORT")
    print("-" * 60)
    site_dict = site_def.model_dump(exclude_none=True)
    val_result = validate_site_definition(site_dict)

    if not val_result.valid:
        print("❌ Strict Validation Failed:")
        print(val_result.format_report())
        sys.exit(1)

    print("✅ Strict Validation Succeeded (100% conformant with site_schema.json).")

    out_json_path = Path(args.output_json)
    with open(out_json_path, "w", encoding="utf-8") as f:
        json.dump(site_dict, f, indent=2)
    print(f"💾 Saved validated site definition to: {out_json_path.resolve()}")

    # If dry-run, stop before Playwright
    if args.dry_run:
        print("\n" + "=" * 75)
        print("🎉 DRY RUN COMPLETE!")
        print(f"   All assets generated and validated.")
        print(f"   To render into Google Sites, run:")
        print(f"     python site_builder.py --json {out_json_path.name}")
        print("=" * 75 + "\n")
        return

    # --------------------------------------------------------------------------
    # STAGE 5: DETERMINISTIC GOOGLE SITES RENDERING (Playwright)
    # --------------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("🌐 STAGE 5: PLAYWRIGHT GOOGLE SITES RENDERING")
    print("-" * 60)
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            args.data_dir,
            headless=args.headless,
            viewport={"width": 1440, "height": 900}
        )
        page = context.pages[0] if context.pages else context.new_page()

        try:
            open_google_sites(page)
            build_site_from_json(page, site_dict)

            if not args.headless:
                try:
                    input("\n👉 Generation complete! Review your site in the browser, then press Enter to close...")
                except (KeyboardInterrupt, EOFError):
                    pass
        finally:
            print("Closing browser session...")
            try:
                context.close()
            except Exception:
                pass
            print("✅ Finished.")


if __name__ == "__main__":
    main()
