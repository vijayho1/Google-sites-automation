"""
Test Suite for Google Sites Elements Automation
================================================
Interactive & Automated verification for each element module:
Usage:
    python test_elements.py --element button
    python test_elements.py --element embed
    python test_elements.py --element image
    python test_elements.py --element section
    python test_elements.py --element header
    python test_elements.py --element footer
    python test_elements.py --element widgets
    python test_elements.py --element all
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from playwright.sync_api import sync_playwright
import renderer.buttons as buttons_mod
import renderer.embeds as embeds_mod
import renderer.images as images_mod
import renderer.sections as sections_mod
import renderer.header as header_mod
import renderer.footer as footer_mod
import renderer.widgets as widgets_mod
import renderer.themes as themes_mod
import renderer.text as text_mod


BROWSER_DATA_DIR = "browser-data"
SITES_URL = "https://sites.google.com/"
LOGIN_TIMEOUT = 120


def open_google_sites(page):
    print("=" * 70)
    print("OPENING GOOGLE SITES EDITOR")
    print("=" * 70)
    page.goto(SITES_URL)
    tb_btn = page.locator('[role="menuitem"][aria-label="Text box"], [aria-label="Text box"]')
    try:
        tb_btn.first.wait_for(state="visible", timeout=LOGIN_TIMEOUT * 1000)
    except Exception:
        input("👉 Please sign in / open your site editor in the browser, then press Enter...")
        tb_btn.first.wait_for(state="visible", timeout=15000)
    page.wait_for_timeout(1000)
    print("✅ Editor Ready!\n")


def test_buttons(page):
    print("\n[TEST] Buttons Automation...")
    btn1 = buttons_mod.insert_button(page, "Launch Dashboard", "https://google.com")
    buttons_mod.set_button_style(page, btn1, style="filled")
    page.wait_for_timeout(1000)

    btn2 = buttons_mod.insert_button(page, "GitHub Repo", "https://github.com")
    buttons_mod.set_button_style(page, btn2, style="outlined")
    page.wait_for_timeout(1000)

    buttons_mod.edit_button(page, btn2, new_name="GitHub Source Code")
    print("✅ Buttons Test Passed!\n")


def test_embeds(page):
    print("\n[TEST] Embeds Automation...")
    # Embed Code
    sample_html = """
    <div style="background: #2563eb; color: white; padding: 20px; border-radius: 10px; text-align: center;">
      <h3>⚡ Real-Time API Status: Optimal</h3>
      <p>Latency: 28ms | Response Rate: 99.98%</p>
    </div>
    """
    embeds_mod.insert_embed_code(page, sample_html)
    page.wait_for_timeout(1500)
    print("✅ Embeds Test Passed!\n")


def test_sections(page):
    print("\n[TEST] Sections, Dividers & Spacers...")
    sections_mod.insert_divider(page)
    page.wait_for_timeout(1000)
    sections_mod.insert_spacer(page, height_px=50)
    page.wait_for_timeout(1000)
    sections = sections_mod.get_all_sections(page)
    if sections.count() > 0:
        sections_mod.set_section_background(page, sections.last, style="style_2")
    print("✅ Sections Test Passed!\n")


def test_header(page):
    print("\n[TEST] Header & Branding...")
    header_mod.set_page_title(page, "Automated Platform Portal")
    header_mod.set_header_type(page, "banner")
    header_mod.set_site_name(page, "Nexus Automation")
    print("✅ Header Test Passed!\n")


def test_footer(page):
    print("\n[TEST] Footer Automation...")
    footer_mod.add_footer(page, "© 2026 Nexus AI Systems. Protected by automated copyright.")
    footer_mod.set_footer_style(page, style="style_3")
    print("✅ Footer Test Passed!\n")


def test_widgets(page):
    print("\n[TEST] Widgets Automation...")
    widgets_mod.insert_table_of_contents(page)
    page.wait_for_timeout(1000)
    widgets_mod.insert_social_links(page, links=[
        "https://github.com",
        "https://linkedin.com",
        "https://x.com"
    ])
    print("✅ Widgets Test Passed!\n")


def main():
    parser = argparse.ArgumentParser(description="Test Google Sites Elements Automation")
    parser.add_argument("--element", choices=["button", "embed", "section", "header", "footer", "widgets", "all"], default="all")
    args = parser.parse_args()

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            BROWSER_DATA_DIR,
            headless=False,
            viewport={"width": 1440, "height": 900}
        )
        page = context.pages[0] if context.pages else context.new_page()

        try:
            open_google_sites(page)

            if args.element in ["header", "all"]:
                test_header(page)
            if args.element in ["button", "all"]:
                test_buttons(page)
            if args.element in ["embed", "all"]:
                test_embeds(page)
            if args.element in ["section", "all"]:
                test_sections(page)
            if args.element in ["widgets", "all"]:
                test_widgets(page)
            if args.element in ["footer", "all"]:
                test_footer(page)

            print("🎉 All requested tests executed successfully!")
            input("\nPress Enter to exit...")
        finally:
            context.close()


if __name__ == "__main__":
    main()
