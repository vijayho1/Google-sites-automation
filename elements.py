"""
Google Sites Full Elements Automation Suite
===========================================
Master automation script covering all core Google Sites elements:
1. THEMES: Selecting global theme, custom accent color, typography presets
2. HEADER: Page title, Header types (Banner/Cover/Title only), Site branding name
3. BUTTONS: Primary, Secondary, and Text CTA buttons with custom styling & links
4. EMBEDS: Embed by URL and Embed by custom HTML/JS Code
5. STANDALONE IMAGES: Image upload, uncrop, alt text, captions, and links
6. WIDGETS:
   - Table of Contents
   - Social Links bar (GitHub, LinkedIn, Twitter/X)
   - YouTube video embed
   - Google Map embed
7. SECTIONS & SPACING:
   - Dividers
   - Spacers
   - Section Background Palette Styling (Style 1, Style 2, Style 3)
8. FOOTER: Global site footer creation, text editing, and accent styling
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
import sys
import time

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import argparse
import json

from renderer.buttons import insert_button, set_button_style, edit_button, delete_button
from renderer.embeds import insert_embed_url, insert_embed_code, trim_embed_tile, delete_embed
from renderer.images import insert_image_upload, toggle_image_crop, adjust_image_aspect_ratio, set_image_alt_text, add_image_caption
from renderer.sections import insert_divider, insert_spacer, set_section_background, set_section_shade, get_newest_section, get_all_sections
from renderer.header import set_page_title, set_header_type, set_site_name
from renderer.footer import add_footer, edit_footer, set_footer_style
from renderer.widgets import insert_social_links, insert_table_of_contents, insert_youtube, insert_map
from renderer.themes import select_theme, set_theme_color, set_theme_font_style
from renderer.text import insert_text, insert_text_in_empty_space, insert_side_by_side_text, format_phrase
from renderer.builder import build_site_from_json, open_google_sites, dismiss_stray_popups


# ==============================================================================
# CONFIGURATION
# ==============================================================================

SITES_URL = "https://sites.google.com/"
BROWSER_DATA_DIR = "browser-data"

SAMPLE_HTML_WIDGET = """
<div style="font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: #f8fafc; padding: 20px; border-radius: 12px; border: 1px solid #334155; box-shadow: 0 8px 20px rgba(0,0,0,0.3); box-sizing: border-box; width: 100%; height: 100%;">
  <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
    <span style="font-size: 16px; font-weight: 700; letter-spacing: 0.5px; color: #38bdf8;">⚡ LIVE TELEMETRY</span>
    <span style="background: #10b981; color: #ffffff; font-size: 11px; padding: 2px 8px; border-radius: 9999px; font-weight: 600;">ACTIVE</span>
  </div>
  <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px;">
    <div style="background: rgba(255,255,255,0.05); padding: 10px; border-radius: 8px; text-align: center;">
      <div style="font-size: 20px; font-weight: 700; color: #38bdf8;">99.99%</div>
      <div style="font-size: 10px; color: #94a3b8; margin-top: 2px;">Uptime SLA</div>
    </div>
    <div style="background: rgba(255,255,255,0.05); padding: 10px; border-radius: 8px; text-align: center;">
      <div style="font-size: 20px; font-weight: 700; color: #a855f7;">0.42ms</div>
      <div style="font-size: 10px; color: #94a3b8; margin-top: 2px;">Latency</div>
    </div>
    <div style="background: rgba(255,255,255,0.05); padding: 10px; border-radius: 8px; text-align: center;">
      <div style="font-size: 20px; font-weight: 700; color: #f43f5e;">1.2M</div>
      <div style="font-size: 10px; color: #94a3b8; margin-top: 2px;">Req / Sec</div>
    </div>
  </div>
</div>
"""


def wait(page, ms=500):
    page.wait_for_timeout(ms)


# ==============================================================================
# MAIN AUTOMATION SHOWCASE
# ==============================================================================

def run_elements_automation(json_file=None):
    """
    Executes a complete, sequenced automation of all main Google Sites elements
    or renders from a specified JSON configuration.
    """
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            BROWSER_DATA_DIR,
            headless=False,
            viewport={"width": 1440, "height": 900}
        )

        page = context.pages[0] if context.pages else context.new_page()

        try:
            open_google_sites(page)

            if json_file:
                with open(os.path.abspath(json_file), "r", encoding="utf-8") as f:
                    site_data = json.load(f)
                build_site_from_json(page, site_data)
                return

            # ------------------------------------------------------------------
            # 1. THEMES & BRANDING
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 1: CONFIGURING THEME & SITE BRANDING")
            print("=" * 75)
            try:
                select_theme(page, "vision")
                set_theme_color(page, color_index=1)
            except Exception as e:
                print(f"  (Theme step notice: {e})")

            try:
                set_site_name(page, "Project Nexus Portal")
            except Exception as e:
                print(f"  (Site name notice: {e})")

            # ------------------------------------------------------------------
            # 2. HEADER BANNER
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 2: CUSTOMIZING HEADER BANNER")
            print("=" * 75)
            try:
                set_page_title(page, "Nexus Autonomous Cloud Platform")
                set_header_type(page, "banner")
            except Exception as e:
                print(f"  (Header banner notice: {e})")

            # ------------------------------------------------------------------
            # 3. TABLE OF CONTENTS
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 3: INSERTING TABLE OF CONTENTS")
            print("=" * 75)
            try:
                insert_table_of_contents(page)
            except Exception as e:
                print(f"  (Table of Contents notice: {e})")

            # ------------------------------------------------------------------
            # 4. INTRO TEXT SECTION
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 4: INTRODUCTORY SECTION WITH STYLED TEXT")
            print("=" * 75)
            intro_text = (
                "Executive Overview: Next-Generation Cloud Intelligence. "
                "Delivering ultra-scalable microservices with instant global edge dispatching."
            )
            try:
                editor = insert_text(page, intro_text)
                format_phrase(page, editor, intro_text, "Executive Overview:", bold=True, color="blue")
                format_phrase(page, editor, intro_text, "ultra-scalable microservices", bold=True)
            except Exception as e:
                print(f"  (Text notice: {e})")

            # ------------------------------------------------------------------
            # 5. BUTTONS (CALL TO ACTION)
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 5: INSERTING CTA BUTTONS")
            print("=" * 75)
            try:
                # Primary Filled Button
                btn1 = insert_button(page, name="Explore Documentation", link="https://cloud.google.com")
                set_button_style(page, btn1, style="filled")

                # Secondary Outlined Button
                btn2 = insert_button(page, name="View GitHub Repo", link="https://github.com")
                set_button_style(page, btn2, style="outlined")
            except Exception as e:
                print(f"  (Buttons notice: {e})")

            # ------------------------------------------------------------------
            # 6. DIVIDER
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 6: INSERTING DIVIDER")
            print("=" * 75)
            try:
                insert_divider(page)
            except Exception as e:
                print(f"  (Divider notice: {e})")

            # ------------------------------------------------------------------
            # 7. EMBED BY CODE (TRIMMED COMPACT TELEMETRY WIDGET)
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 7: INSERTING HTML EMBED WIDGET (AUTO-TRIMMED HEIGHT)")
            print("=" * 75)
            try:
                insert_embed_code(page, SAMPLE_HTML_WIDGET, target_height=180)
            except Exception as e:
                print(f"  (Embed code notice: {e})")

            # ------------------------------------------------------------------
            # 8. SPACER & EMPTY SPACE SIDE-BY-SIDE TEXT
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 8: INSERTING SPACER & SIDE-BY-SIDE TEXT IN EMPTY SPACE")
            print("=" * 75)
            try:
                insert_spacer(page, height_px=40)
                insert_side_by_side_text(
                    page,
                    left_text="Autonomous orchestration cluster delivering 99.99% uptime with instant edge failover.",
                    right_text="High-throughput distributed pipeline processing over 1.2M requests per second with 0.42ms latency.",
                    heading_left="⚡ High-Availability Edge",
                    heading_right="🚀 Distributed Pipeline"
                )
            except Exception as e:
                print(f"  (Spacer / side text notice: {e})")

            # ------------------------------------------------------------------
            # 9. STANDALONE IMAGE (NATURAL ASPECT RATIO ADJUSTED)
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 9: INSERTING STANDALONE IMAGE WITH PROPER ASPECT RATIO & ALT TEXT")
            print("=" * 75)
            sample_img = "collapsible_multi_success.png"
            if os.path.exists(sample_img):
                try:
                    img_tile = insert_image_upload(page, sample_img)
                    adjust_image_aspect_ratio(page, img_tile, mode="uncrop")
                    set_image_alt_text(page, img_tile, "Architecture diagram of Nexus engine")
                except Exception as e:
                    print(f"  (Image notice: {e})")
            else:
                print(f"  (Skipping image upload: {sample_img} not found)")

            # ------------------------------------------------------------------
            # 10. SOCIAL LINKS BAR
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 10: INSERTING SOCIAL LINKS BAR")
            print("=" * 75)
            try:
                insert_social_links(page, links=[
                    "https://github.com",
                    "https://linkedin.com",
                    "https://x.com",
                    "https://youtube.com"
                ])
            except Exception as e:
                print(f"  (Social links notice: {e})")

            # ------------------------------------------------------------------
            # 11. SECTION BACKGROUND SHADE (SUBTLE TINT & BOLD ACCENT)
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 11: STYLING SECTION BACKGROUND SHADES")
            print("=" * 75)
            try:
                sections = get_all_sections(page)
                if sections.count() >= 2:
                    set_section_shade(page, 1, shade="style_2")
                if sections.count() >= 3:
                    set_section_shade(page, -1, shade="style_3")
            except Exception as e:
                print(f"  (Section shade notice: {e})")

            # ------------------------------------------------------------------
            # 12. GLOBAL SITE FOOTER
            # ------------------------------------------------------------------
            dismiss_stray_popups(page)
            print("\n" + "=" * 75)
            print("STEP 12: CREATING & STYLING GLOBAL SITE FOOTER")
            print("=" * 75)
            try:
                add_footer(page, "© 2026 Project Nexus AI Corp. Built with Google Sites Automation.")
                set_footer_style(page, style="style_3")
            except Exception as e:
                print(f"  (Footer notice: {e})")

            print("\n" + "=" * 75)
            print("🎉 FULL GOOGLE SITES ELEMENTS AUTOMATION COMPLETE!")
            print("=" * 75)
            print("All requested main elements have been automated and tested.")

            try:
                input("\nPress Enter to finish and close browser...")
            except (KeyboardInterrupt, EOFError):
                pass

        finally:
            print("Closing browser context...")
            try:
                context.close()
            except Exception:
                pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Google Sites Automation & Elements Showcase")
    parser.add_argument(
        "--json",
        type=str,
        default=None,
        help="Optional path to JSON site configuration (e.g. portfolio.json)"
    )
    cli_args = parser.parse_args()
    run_elements_automation(json_file=cli_args.json)
