"""
Google Sites JSON Generator CLI
===============================
Takes any structured JSON site definition (or a PDF source document like ACE Scanner)
and generates a complete, styled Google Site using Playwright automation.

New Features:
  • --login     : Prompts you to log into a new or secondary Google account before building.
  • --site-url  : Targets an existing Google Site editor URL instead of creating a blank site.
  • --pdf       : Automatically maps and generates the site from an engineering PDF.
  • --data-dir  : Selects persistent browser profile directory to isolate multiple accounts.

Usage:
    # 1. Login to a new account first:
    python site_builder.py --login --site-url "https://sites.google.com/d/.../edit"

    # 2. Build the site from the scanned PDF:
    python site_builder.py --pdf "/home/vijay/Downloads/ACE Scanner_20260928.pdf"

    # 3. Build directly into an existing site URL:
    python site_builder.py --json digital_electronics_twsl_site.json --site-url "https://sites.google.com/d/13E_WQSWJkzQYOC5v0YyfVwR9lRDN8ndc/p/1U_lvsjuliItt3F6c8RpNXTmIE_tlpZnV/edit"
"""

import os
import sys
import json
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from renderer.builder import build_site_from_json, open_google_sites
from validation.validator import validate_site_file
from assets.manager import AssetManager

BROWSER_DATA_DIR = "browser-data"
DEFAULT_TWSL_SITE_JSON = "digital_electronics_twsl_site.json"


def ensure_pdf_assets(pdf_path: str):
    """Ensure visual diagrams for the digital electronics lab PDF are generated."""
    assets_needed = [
        "assets/generated/and_gate_indicator.png",
        "assets/generated/nand_universal_impl.png",
        "assets/generated/nor_universal_impl.png",
        "assets/generated/or_gate_simplified.png",
        "assets/generated/twos_complement_flow.png",
    ]
    missing = [p for p in assets_needed if not os.path.exists(p)]
    if missing:
        print(f"👉 Generating educational diagrams for PDF ({len(missing)} missing)...")
        from scratch.generate_pdf_assets import main as generate_assets
        generate_assets()
    else:
        print("✅ All diagram assets for the digital electronics activity are ready.")


def main():
    parser = argparse.ArgumentParser(description="Generate a complete Google Site from a JSON configuration or PDF.")
    parser.add_argument(
        "--json",
        type=str,
        default=None,
        help=f"Path to JSON file containing site definition (default: {DEFAULT_TWSL_SITE_JSON} if PDF is specified)"
    )
    parser.add_argument(
        "--pdf",
        type=str,
        default=None,
        help="Path to PDF source document (e.g. /home/vijay/Downloads/ACE Scanner_20260928.pdf)"
    )
    parser.add_argument(
        "--site-url",
        type=str,
        default=None,
        help="Existing Google Site editor URL to build into (e.g. https://sites.google.com/d/.../edit)"
    )
    parser.add_argument(
        "--login",
        action="store_true",
        help="Open browser interactively to log in to a Google account before building"
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser in headless mode (default: visible GUI window)"
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default=BROWSER_DATA_DIR,
        help="Playwright user data directory (default: browser-data)"
    )
    args = parser.parse_args()

    # Determine target JSON
    target_json = args.json
    if not target_json:
        if args.pdf or os.path.exists(DEFAULT_TWSL_SITE_JSON):
            target_json = DEFAULT_TWSL_SITE_JSON
        else:
            target_json = "portfolio.json"

    json_path = os.path.abspath(target_json)

    # If PDF is specified, ensure its assets are built
    if args.pdf:
        print(f"📄 Source PDF referenced: {args.pdf}")
        ensure_pdf_assets(args.pdf)

    if not os.path.exists(json_path):
        print(f"❌ Error: JSON file '{target_json}' not found at {json_path}")
        sys.exit(1)

    # 1. Strict Validation
    val_result = validate_site_file(json_path)
    if not val_result.valid:
        print("\n" + "=" * 75)
        print("❌ SITE DEFINITION VALIDATION FAILED")
        print("=" * 75)
        print(val_result.format_report())
        sys.exit(1)

    site_def = val_result.site_definition

    # 2. Asset Resolution
    asset_mgr = AssetManager()
    site_def, asset_errors = asset_mgr.resolve_site_assets(site_def)
    if asset_errors:
        print("\n⚠️ Asset Resolution Notices:")
        for err in asset_errors:
            print(f"   • {err}")

    site_data = site_def.model_dump(exclude_none=True)

    print("\n" + "=" * 75)
    print("🌐 GOOGLE SITES AUTOMATION ENGINE")
    print(f"   Config     : {target_json}")
    print(f"   Site Name  : {site_data.get('site_name', 'Untitled')}")
    print(f"   Target URL : {args.site_url or 'New Blank Site'}")
    print(f"   Profile Dir: {os.path.abspath(args.data_dir)}")
    print("=" * 75)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            args.data_dir,
            headless=args.headless,
            viewport={"width": 1440, "height": 900},
            args=["--no-first-run", "--no-default-browser-check"]
        )
        page = context.pages[0] if context.pages else context.new_page()

        try:
            # Handle interactive login requested by user
            if args.login:
                print("\n" + "-" * 70)
                print("🔑 LOGIN MODE ACTIVATED")
                print("   Please sign into your Google account in the open browser window.")
                print("   If you need to switch accounts or enter 2FA, do so now.")
                print("-" * 70)
                login_target = args.site_url or "https://accounts.google.com/ServiceLogin?continue=https://sites.google.com/"
                page.goto(login_target, wait_until="domcontentloaded", timeout=45000)
                try:
                    input("\n👉 Press Enter once you have completed sign-in and are ready to build...")
                except (KeyboardInterrupt, EOFError):
                    pass

            # Open Google Sites editor
            open_google_sites(page, timeout=60, site_url=args.site_url)

            # Build Site
            build_site_from_json(page, site_data)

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
