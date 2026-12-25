# Google Sites Automation: Capabilities, Architecture & Specifications

This document consolidates the complete project overview, capabilities, JSON schema specification, builder orchestration engines, complete example configurations, directory structure, and documentation for the **Google Sites Automation Suite**.

---

## 1. Project Capabilities Overview

The Google Sites Automation Suite is a production-grade, end-to-end browser automation framework built with **Python** and **Playwright**. It provides two primary workflows:
1. **Declarative JSON-to-Site Builder**: Renders a complete, styled, multi-page Google Site from a single JSON specification.
2. **Programmatic Python API**: Fine-grained element automation functions that can be invoked individually.

### Supported Elements & Features

* **Themes & Global Styling** (`renderer/themes.py`):
  * Switch between Google Sites themes (`Simple`, `Aristotle`, `Diplomat`, `Vision`, `Level`, `Impression`).
  * Apply theme accent colors via color preset indices or custom HEX values.
  * Configure typography styles (`classic`, `light`, `heavy`, etc.).

* **Header, Banner & Branding** (`renderer/header.py`):
  * Set Site Name (top-left branding/header).
  * Set Page Title text.
  * Switch header types: `Cover`, `Large banner`, `Banner`, `Title only`.
  * Upload custom banner images or reset to theme default.

* **Multi-Page Hierarchy** (`renderer/pages.py`, `pages.py`):
  * Create top-level pages.
  * Create nested subpages (arbitrary depth / parent-child relationships).
  * Navigate between pages.
  * Rename, duplicate, and delete pages.
  * Expand page trees and inspect active pages.

* **Typography & Substring Formatting** (`renderer/text.py`, `function_based.py`):
  * Insert text boxes and multi-column / side-by-side text layouts.
  * Insert text into empty canvas slots beside existing tiles.
  * Substring selection across split DOM nodes using TreeWalker.
  * Format text with Bold, Italic, Underline, custom fonts (e.g., Roboto, Open Sans), font sizes, and color palettes.

* **Buttons (CTAs)** (`renderer/buttons.py`):
  * Insert buttons with custom label text and target destination URLs.
  * Toggle button styles: `Filled`, `Outlined`, or `Text`.
  * Edit button labels/links dynamically or delete buttons.

* **Embeds (HTML/JS & URLs)** (`renderer/embeds.py`):
  * Embed by URL (web page previews, whole-page embeds).
  * Embed by Code (raw HTML, CSS, JavaScript widgets, iframes, telemetry dashboards).
  * Vertical tile height trimming to prevent scrollbars or excess whitespace.

* **Standalone Images** (`renderer/images.py`):
  * Upload local image files directly to the canvas.
  * Toggle Crop / Uncrop / aspect-ratio adjustment.
  * Set Alt Text (SEO / accessibility) or mark as decorative.
  * Add captions and clickable hyperlinks to images.

* **Content Blocks (Layouts 1–6)** (`content_blocks.py`):
  * Automates all 6 pre-configured Google Sites content layouts:
    1. *Image and caption*
    2. *Two-column image and captions*
    3. *Three images*
    4. *Three-column image and captions*
    5. *Two-column image and side captions*
    6. *Four-column image and captions*
  * Placeholder image uploads and text population.
  * Grid movement across columns (`Complete Left`, `Middle / Center`, `Complete Right`).
  * Drag-and-drop tile swapping and reordering.
  * Text and image alignment controls.

* **Collapsible Groups / Accordions** (`collapsible.py`):
  * Insert collapsible accordion groups.
  * Detect dual-editor containers to write distinct heading and body text.

* **Interactive Widgets** (`renderer/widgets.py`):
  * Table of Contents: Insert dynamic, auto-updating TOC blocks.
  * Social Links Bar: Insert multi-link profile bars (GitHub, LinkedIn, Twitter/X, YouTube) with custom icon sizes, shapes, and styles.
  * Image Carousel: Create auto-scrolling multi-image carousels with configurable speeds and navigation dots.
  * YouTube: Embed videos by direct URL or search term.
  * Google Maps: Embed interactive maps by search query.

* **Sections, Dividers, Spacers & Backgrounds** (`renderer/sections.py`):
  * Insert dividers (horizontal rules) and spacers with custom pixel heights.
  * Switch section shades: `Style 1` (default), `Style 2` (light shade), `Style 3` (accent color), or custom image backgrounds.
  * Duplicate and delete canvas sections.

* **Global Footer** (`renderer/footer.py`):
  * Add and edit global site footer text.
  * Apply footer background styles (`Style 1`, `Style 2`, `Style 3`).
  * Toggle footer visibility per page.

* **Reliability & Testing Infrastructure**:
  * Persistent Chromium profile (`browser-data`) to retain Google account logins across runs.
  * Smart editor detection and blank site initialization.
  * Stray modal/pop-up auto-dismissal (Google Bar, account switchers, Material dialog scrims).
  * Headless and GUI execution modes.
  * Modular test runner (`test_elements.py --element <element>`).

---

## 2. Declarative Schema: `site_schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "GoogleSitesAutomationSchema",
  "description": "Universal declarative schema for generating complete, multi-page Google Sites with AI",
  "site_name": "Nexus Autonomous Systems",
  "theme": {
    "name": "vision",
    "color_index": 0,
    "font_style": "classic"
  },
  "header": {
    "title": "Nexus | Autonomous Cloud & Agentic Infrastructure",
    "type": "banner"
  },
  "sections": [
    {
      "name": "hero_overview",
      "shade": "style_1",
      "elements": [
        {
          "type": "table_of_contents"
        },
        {
          "type": "text",
          "text": "Executive Summary: Architecting resilient multi-region cloud intelligence and high-throughput agent swarms with sub-millisecond execution.",
          "formatting": [
            {
              "phrase": "Executive Summary:",
              "bold": true,
              "color": "blue"
            },
            {
              "phrase": "sub-millisecond execution",
              "bold": true,
              "underline": true
            }
          ]
        },
        {
          "type": "button",
          "name": "Explore Documentation",
          "link": "https://cloud.google.com",
          "style": "filled"
        },
        {
          "type": "button",
          "name": "View GitHub Repository",
          "link": "https://github.com",
          "style": "outlined"
        }
      ]
    },
    {
      "name": "live_telemetry_widget",
      "shade": "style_2",
      "elements": [
        {
          "type": "text",
          "text": "Real-Time System Telemetry",
          "formatting": [
            {
              "phrase": "Real-Time System Telemetry",
              "bold": true
            }
          ]
        },
        {
          "type": "embed_code",
          "height": 180,
          "code": "<div style=\"font-family:'Segoe UI',sans-serif;background:linear-gradient(135deg,#090d16,#151d2f);color:#f8fafc;padding:20px;border-radius:12px;border:1px solid #1e293b;box-sizing:border-box;width:100%;height:100%;\"><div style=\"display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;\"><span style=\"font-size:16px;font-weight:700;color:#38bdf8;\">⚡ LIVE TELEMETRY</span><span style=\"background:#10b981;color:#fff;font-size:11px;padding:2px 8px;border-radius:9999px;font-weight:600;\">ACTIVE</span></div><div style=\"display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;\"><div style=\"background:rgba(255,255,255,0.05);padding:10px;border-radius:8px;text-align:center;\"><div style=\"font-size:20px;font-weight:700;color:#38bdf8;\">99.99%</div><div style=\"font-size:10px;color:#94a3b8;margin-top:2px;\">Uptime SLA</div></div><div style=\"background:rgba(255,255,255,0.05);padding:10px;border-radius:8px;text-align:center;\"><div style=\"font-size:20px;font-weight:700;color:#a855f7;\">0.42ms</div><div style=\"font-size:10px;color:#94a3b8;margin-top:2px;\">Latency</div></div><div style=\"background:rgba(255,255,255,0.05);padding:10px;border-radius:8px;text-align:center;\"><div style=\"font-size:20px;font-weight:700;color:#f43f5e;\">1.2M</div><div style=\"font-size:10px;color:#94a3b8;margin-top:2px;\">Req/Sec</div></div></div></div>"
        }
      ]
    },
    {
      "name": "architecture_columns",
      "shade": "style_1",
      "elements": [
        {
          "type": "divider"
        },
        {
          "type": "side_by_side_text",
          "heading_left": "⚡ High-Availability Edge",
          "left_text": "Autonomous orchestration cluster delivering 99.99% uptime with instant edge failover.",
          "heading_right": "🚀 Distributed Pipeline",
          "right_text": "High-throughput distributed pipeline processing over 1.2M requests per second with 0.42ms latency."
        },
        {
          "type": "collapsible",
          "title": "⚡ Distributed Autonomous Agent Orchestration",
          "content": "Engineered autonomous AI swarm architecture capable of code refactoring, self-healing Playwright browser automation, and continuous verification across multi-region clusters."
        },
        {
          "type": "spacer",
          "height": 40
        }
      ]
    },
    {
      "name": "social_connect",
      "shade": "style_3",
      "elements": [
        {
          "type": "text",
          "text": "Connect with the Engineering Team",
          "formatting": [
            {
              "phrase": "Connect with the Engineering Team",
              "bold": true
            }
          ]
        },
        {
          "type": "social_links",
          "links": [
            "https://github.com",
            "https://linkedin.com",
            "https://x.com",
            "https://youtube.com"
          ]
        }
      ]
    }
  ],
  "pages": [
    {
      "name": "Projects",
      "header": {
        "title": "Core Engineering Projects",
        "type": "banner"
      },
      "sections": [
        {
          "name": "projects_intro",
          "shade": "style_1",
          "elements": [
            {
              "type": "text",
              "text": "Explore key open-source and enterprise projects developed by Nexus Systems.",
              "formatting": [
                {
                  "phrase": "Nexus Systems",
                  "bold": true
                }
              ]
            }
          ]
        }
      ],
      "subpages": [
        {
          "name": "Agentic Platform",
          "header": {
            "title": "Agentic Platform Architecture",
            "type": "banner"
          },
          "sections": [
            {
              "name": "agentic_details",
              "shade": "style_2",
              "elements": [
                {
                  "type": "text",
                  "text": "Detailed architecture and benchmarks for the self-healing multi-agent platform."
                }
              ]
            }
          ]
        }
      ]
    },
    {
      "name": "Documentation",
      "header": {
        "title": "Developer Documentation & API Guides",
        "type": "banner"
      },
      "sections": [
        {
          "name": "docs_overview",
          "shade": "style_1",
          "elements": [
            {
              "type": "text",
              "text": "Quickstart guides, SDK references, and deployment pipelines."
            }
          ]
        }
      ]
    }
  ],
  "footer": {
    "text": "© 2026 Nexus Autonomous Systems Corp. Built with Google Sites Automation.",
    "style": "style_3"
  }
}
```

---

## 3. Site Builder & Orchestration Engine

### A. CLI Runner: `site_builder.py`

```python
"""
Google Sites JSON Generator CLI
===============================
Takes any structured JSON site definition and generates a complete,
styled Google Site using Playwright automation.

Usage:
    python site_builder.py --json portfolio.json
    python site_builder.py --json my_site.json --headless
"""

import os
import sys
import json
import argparse
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from renderer.builder import build_site_from_json, open_google_sites

BROWSER_DATA_DIR = "browser-data"


def main():
    parser = argparse.ArgumentParser(description="Generate a complete Google Site from a JSON configuration.")
    parser.add_argument(
        "--json",
        type=str,
        default="portfolio.json",
        help="Path to JSON file containing site definition (default: portfolio.json)"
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

    json_path = os.path.abspath(args.json)
    if not os.path.exists(json_path):
        print(f"❌ Error: JSON file '{args.json}' not found at {json_path}")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        try:
            site_data = json.load(f)
        except json.JSONDecodeError as err:
            print(f"❌ Error parsing JSON file: {err}")
            sys.exit(1)

    print("\n" + "=" * 75)
    print(f"🌐 GOOGLE SITES AUTOMATION ENGINE")
    print(f"   Config: {args.json} | Site Name: {site_data.get('site_name', 'Untitled')}")
    print("=" * 75)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            args.data_dir,
            headless=args.headless,
            viewport={"width": 1440, "height": 900}
        )
        page = context.pages[0] if context.pages else context.new_page()

        try:
            open_google_sites(page)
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
```

### B. Orchestration Engine: `renderer/builder.py`

```python
"""
Google Sites JSON-Driven Site Builder Engine
============================================
Translates structured JSON site definitions into automated Google Sites actions:
- Applies Themes, accent colors, and typography presets
- Configures Header types and Page titles
- Sequentially builds Sections, setting background styles (Style 1, 2, 3, Image)
- Dispatches and automates all supported elements:
  * Rich Text boxes with substring formatting (bold, italic, fonts, colors, sizes)
  * Action CTA Buttons (Filled, Outlined, Text)
  * Embeds (Raw HTML/JS code widgets & URLs)
  * Collapsible Groups (Heading & Body text)
  * Social Links Bars
  * Table of Contents
  * Images (Uploads, uncrop, alt text, captions)
  * Dividers and Spacers
  * Global Site Footers with background palettes
"""

import os
import json
import time
from typing import Dict, Any, List

from renderer.buttons import insert_button, set_button_style, open_insert_tab
from renderer.embeds import insert_embed_code, insert_embed_url, trim_embed_tile
from renderer.images import insert_image_upload, toggle_image_crop, adjust_image_aspect_ratio, set_image_alt_text, add_image_caption
from renderer.sections import insert_divider, insert_spacer, set_section_background, set_section_shade, get_all_sections, get_newest_section
from renderer.header import set_page_title, set_header_type, set_site_name, change_header_image
from renderer.footer import add_footer, set_footer_style
from renderer.widgets import insert_social_links, insert_table_of_contents, insert_image_carousel
from renderer.themes import select_theme, set_theme_color, set_theme_font_style
from renderer.text import insert_text, insert_text_in_empty_space, insert_side_by_side_text, format_phrase
from renderer.pages import create_page, create_subpage, navigate_to_page
import collapsible as collapsible_mod


def wait(page, ms=400):
    page.wait_for_timeout(ms)


def dismiss_stray_popups(page):
    """Dismiss any stray Google Bar, account switcher, or leftover modal dialogs that might intercept pointer events."""
    try:
        popup = page.locator('div.gb_Sa, iframe[name="account"], div.Vt91Id, div.QSj8ac:visible').first
        if popup.count() > 0 and popup.is_visible():
            page.keyboard.press("Escape")
            page.wait_for_timeout(200)

        scrim = page.locator('div.VfPpkd-Sx9Kwc:visible, div.Spkkub:visible').first
        if scrim.count() > 0 and scrim.is_visible():
            close_btn = page.locator('div[jsname="GGAcbc"]:visible, button[aria-label="Close"]:visible, [role="button"][aria-label*="close" i]:visible').first
            if close_btn.count() > 0 and close_btn.is_visible():
                close_btn.click(force=True)
                page.wait_for_timeout(300)
            else:
                page.keyboard.press("Escape")
                page.wait_for_timeout(200)
    except Exception:
        pass


def open_google_sites(page, timeout=40):
    """Open Google Sites editor with intelligent state detection and zero unnecessary delays."""
    print("=" * 75)
    print("INITIALIZING GOOGLE SITES EDITOR")
    print("=" * 75)

    tb_btn = page.locator('[role="menuitem"][aria-label="Text box"], [aria-label="Text box"], [role="tab"]:has-text("Insert")')
    if tb_btn.count() > 0 and tb_btn.first.is_visible():
        print(f"✅ Editor already open | URL: {page.url}\n")
        return

    if "/edit" not in page.url:
        print("👉 Navigating to Google Sites dashboard...")
        try:
            page.goto("https://sites.google.com/u/0/?tgif=c", wait_until="domcontentloaded", timeout=20000)
        except Exception:
            try:
                page.goto("https://sites.google.com/", wait_until="domcontentloaded", timeout=20000)
            except Exception:
                pass
        page.wait_for_timeout(2000)

    start_time = time.time()
    clicked_blank = False
    while time.time() - start_time < timeout:
        current_url = page.url

        if tb_btn.count() > 0 and tb_btn.first.is_visible():
            page.wait_for_timeout(400)
            print(f"✅ Google Sites Editor Ready | URL: {page.url}\n")
            return

        if "accounts.google.com" in current_url:
            print("⚠️ Google Account login detected. Please complete sign-in in the open browser window...")
            page.wait_for_timeout(3000)
            continue

        if "/edit" not in current_url and not clicked_blank:
            blank_tile = page.locator("div.docs-homescreen-templates-templateview-showcase:visible").first
            if blank_tile.count() > 0 and blank_tile.is_visible():
                print("👉 Creating new site from dashboard template...")
                blank_tile.click()
                clicked_blank = True
                page.wait_for_timeout(3000)
                continue

        page.wait_for_timeout(1000)

    if tb_btn.count() > 0 and tb_btn.first.is_visible():
        print(f"✅ Google Sites Editor Ready | URL: {page.url}\n")
        return

    print(f"\n⚠️ Editor not detected within {timeout}s.")
    try:
        input("👉 Please open your Google Sites editor in the browser, then press Enter to continue...")
    except (KeyboardInterrupt, EOFError):
        pass
    tb_btn.first.wait_for(state="visible", timeout=20000)
    print(f"✅ Google Sites Editor Ready | URL: {page.url}\n")


def build_site_from_json(page, site_data: Dict[str, Any]) -> bool:
    """Master generator function: renders a full Google Site from a JSON configuration dict."""
    print("\n" + "=" * 75)
    print("🚀 STARTING JSON-DRIVEN GOOGLE SITES GENERATION")
    print("=" * 75)

    # 1. Site Name & Branding
    site_name = site_data.get("site_name")
    if site_name:
        try:
            set_site_name(page, site_name)
        except Exception as e:
            print(f"  (Site name notice: {e})")

    # 2. Theme Configuration
    theme_cfg = site_data.get("theme", {})
    if theme_cfg:
        print("\n" + "-" * 60)
        print("🎨 CONFIGURING THEME")
        print("-" * 60)
        theme_name = theme_cfg.get("name", "vision")
        try:
            select_theme(page, theme_name)
        except Exception as e:
            print(f"  (Select theme notice: {e})")

        if "color_index" in theme_cfg or "custom_hex" in theme_cfg or "color_name" in theme_cfg:
            try:
                set_theme_color(
                    page,
                    color_index=theme_cfg.get("color_index", 0),
                    custom_hex=theme_cfg.get("custom_hex"),
                    color_name=theme_cfg.get("color_name")
                )
            except Exception as e:
                print(f"  (Theme color notice: {e})")

        if "font_style" in theme_cfg:
            try:
                set_theme_font_style(page, theme_cfg["font_style"])
            except Exception as e:
                print(f"  (Theme font style notice: {e})")

    # 3. Header Configuration
    header_cfg = site_data.get("header", {})
    if header_cfg:
        print("\n" + "-" * 60)
        print("🏷️ CONFIGURING HEADER BANNER")
        print("-" * 60)
        if "title" in header_cfg:
            try:
                set_page_title(page, header_cfg["title"])
            except Exception as e:
                print(f"  (Page title notice: {e})")

        if "type" in header_cfg:
            try:
                set_header_type(page, header_cfg["type"])
            except Exception as e:
                print(f"  (Header type notice: {e})")

        if "image" in header_cfg:
            try:
                change_header_image(page, image_path=header_cfg["image"])
            except Exception as e:
                print(f"  (Header image notice: {e})")

    # 4. Render Home Page Sections & Elements
    sections = site_data.get("sections", []) or site_data.get("home_page", {}).get("sections", [])
    if sections:
        print(f"\n" + "-" * 60)
        print(f"📦 RENDERING {len(sections)} HOME PAGE SECTIONS")
        print("-" * 60)
        _render_sections_list(page, sections)

    # 5. Multi-Page Architecture (Top-Level Pages & Nested Subpages)
    pages_list = site_data.get("pages", [])
    if pages_list:
        print(f"\n" + "-" * 60)
        print(f"📄 PROVISIONING {len(pages_list)} PAGES & SUBPAGES")
        print("-" * 60)
        for p_def in pages_list:
            p_name = p_def.get("name", "New Page")
            print(f"\n👉 Creating Page: '{p_name}'")
            try:
                create_page(page, p_name)
                wait(page, 1000)
            except Exception as pe:
                print(f"  (Page creation notice: {pe})")

            # Page Header
            p_header = p_def.get("header", {})
            if p_header:
                if "title" in p_header:
                    try:
                        set_page_title(page, p_header["title"])
                    except Exception:
                        pass
                if "type" in p_header:
                    try:
                        set_header_type(page, p_header["type"])
                    except Exception:
                        pass

            # Page Sections
            p_sections = p_def.get("sections", [])
            if p_sections:
                _render_sections_list(page, p_sections)

            # Subpages
            for sub_def in p_def.get("subpages", []):
                sub_name = sub_def.get("name", "New Subpage")
                print(f"\n  👉 Creating Subpage under '{p_name}': '{sub_name}'")
                try:
                    create_subpage(page, p_name, sub_name)
                    wait(page, 1000)
                except Exception as se:
                    print(f"  (Subpage creation notice: {se})")

                s_header = sub_def.get("header", {})
                if s_header:
                    if "title" in s_header:
                        try:
                            set_page_title(page, s_header["title"])
                        except Exception:
                            pass
                    if "type" in s_header:
                        try:
                            set_header_type(page, s_header["type"])
                        except Exception:
                            pass

                s_sections = sub_def.get("sections", [])
                if s_sections:
                    _render_sections_list(page, s_sections)

    # 6. Global Site Footer Configuration
    footer_cfg = site_data.get("footer", {})
    if footer_cfg:
        print("\n" + "-" * 60)
        print("🦶 CONFIGURING GLOBAL SITE FOOTER")
        print("-" * 60)
        footer_text = footer_cfg.get("text", "© 2026. All rights reserved.")
        footer_style = footer_cfg.get("style", "style_3")
        try:
            add_footer(page, footer_text)
            if footer_style:
                set_footer_style(page, footer_style)
        except Exception as ftr_err:
            print(f"  (Footer notice: {ftr_err})")

    print("\n" + "=" * 75)
    print("🎉 SITE GENERATION COMPLETE!")
    print("=" * 75)
    return True


def _render_sections_list(page, sections: List[Dict[str, Any]]):
    """Render a list of section definitions on the currently active canvas page."""
    for idx, sec_def in enumerate(sections):
        sec_name = sec_def.get("name", f"Section {idx + 1}")
        sec_style = sec_def.get("style", "style_1")
        elements = sec_def.get("elements", [])

        print(f"\n--- [Section {idx + 1}/{len(sections)}]: '{sec_name}' (Target Style: {sec_style}) ---")
        prev_count = get_all_sections(page).count()

        for el in elements:
            el_type = el.get("type", "").lower()
            try:
                _render_element(page, el_type, el)
            except Exception as el_err:
                print(f"  ⚠️ Error rendering element '{el_type}': {el_err}")

        curr_sections = get_all_sections(page)
        if curr_sections.count() > prev_count:
            target_sec = curr_sections.last
        elif curr_sections.count() > 1:
            target_sec = curr_sections.last
        else:
            target_sec = None

        sec_shade = sec_def.get("shade") or sec_def.get("style", "style_1")
        if target_sec and sec_shade not in ("style_1", "regular", "default", "none"):
            try:
                set_section_shade(page, target_sec, shade=sec_shade, image_path=sec_def.get("image_path"))
            except Exception as bg_err:
                print(f"  (Section shade notice: {bg_err})")


def _render_element(page, el_type: str, el_def: Dict[str, Any]):
    """Internal element dispatcher."""
    dismiss_stray_popups(page)
    open_insert_tab(page)

    if el_type == "text":
        text_content = el_def.get("text", "")
        editor = insert_text(page, text_content)
        for fmt in el_def.get("formatting", []):
            phrase = fmt.get("phrase", "")
            if phrase:
                format_phrase(
                    page,
                    editor,
                    text_content,
                    phrase,
                    bold=fmt.get("bold", False),
                    italic=fmt.get("italic", False),
                    underline=fmt.get("underline", False),
                    font=fmt.get("font"),
                    size=fmt.get("size"),
                    color=fmt.get("color")
                )

    elif el_type == "button":
        name = el_def.get("name", "Click Here")
        link = el_def.get("link", "https://google.com")
        style = el_def.get("style", "filled")
        btn = insert_button(page, name, link)
        if style != "filled":
            set_button_style(page, btn, style)

    elif el_type in ["embed_code", "embed"]:
        code = el_def.get("code")
        url = el_def.get("url")
        target_h = el_def.get("height", 180)
        if code:
            insert_embed_code(page, code, target_height=target_h)
        elif url:
            insert_embed_url(page, url, whole_page=el_def.get("whole_page", True))

    elif el_type == "embed_url":
        url = el_def.get("url", "")
        insert_embed_url(page, url, whole_page=el_def.get("whole_page", True))

    elif el_type in ["side_by_side_text", "two_column_text"]:
        insert_side_by_side_text(
            page,
            left_text=el_def.get("left_text", ""),
            right_text=el_def.get("right_text", ""),
            heading_left=el_def.get("heading_left"),
            heading_right=el_def.get("heading_right")
        )

    elif el_type in ["text_in_empty_space", "side_text"]:
        target_tile = page.locator('TILE:visible, div[role="gridcell"]:visible').last
        insert_text_in_empty_space(
            page,
            target_tile=target_tile,
            text=el_def.get("text", ""),
            position=el_def.get("position", "right")
        )

    elif el_type == "collapsible":
        title = el_def.get("title", "Overview")
        content = el_def.get("content", "")
        collapsible_mod.insert_collapsible_group(page)
        wait(page, 500)
        newest_group = collapsible_mod.get_newest_collapsible_group(page)
        editors = newest_group.locator('div.j6NFV')
        if editors.count() >= 2:
            collapsible_mod.activate_and_write_editor(page, editors.first, title, "Heading")
            collapsible_mod.activate_and_write_editor(page, editors.nth(1), content, "Body")

    elif el_type == "table_of_contents":
        insert_table_of_contents(page)

    elif el_type == "social_links":
        links = el_def.get("links", [])
        insert_social_links(page, links=links)

    elif el_type == "divider":
        insert_divider(page)

    elif el_type == "spacer":
        height = el_def.get("height", 40)
        insert_spacer(page, height_px=height)

    elif el_type == "image":
        img_path = el_def.get("path")
        if img_path and os.path.exists(img_path):
            img_tile = insert_image_upload(page, img_path)
            mode = el_def.get("aspect_ratio", "uncrop" if el_def.get("uncrop", True) else "fit")
            adjust_image_aspect_ratio(page, img_tile, mode=mode)
            if "alt" in el_def:
                set_image_alt_text(page, img_tile, el_def["alt"])
            if "caption" in el_def:
                add_image_caption(page, img_tile, el_def["caption"])
        else:
            print(f"  (Skipping image upload: '{img_path}' not found)")

    else:
        print(f"  ⚠️ Unknown element type: '{el_type}'")
```

---

## 4. Complete Example Site Configurations

### A. `portfolio.json`

```json
{
  "site_name": "Alex Mercer | Portfolio",
  "theme": {
    "name": "vision",
    "color_index": 0,
    "font_style": "classic"
  },
  "header": {
    "title": "Alex Mercer | Senior Full-Stack & AI Systems Architect",
    "type": "banner"
  },
  "sections": [
    {
      "name": "hero_overview",
      "style": "style_1",
      "elements": [
        {
          "type": "table_of_contents"
        },
        {
          "type": "text",
          "text": "Executive Overview: Building scalable distributed infrastructure, agentic AI pipelines, and enterprise automation engines with sub-millisecond efficiency.",
          "formatting": [
            {
              "phrase": "Executive Overview:",
              "bold": true,
              "color": "blue"
            },
            {
              "phrase": "agentic AI pipelines",
              "bold": true
            },
            {
              "phrase": "sub-millisecond efficiency",
              "bold": true,
              "underline": true
            }
          ]
        },
        {
          "type": "button",
          "name": "Explore GitHub Projects",
          "link": "https://github.com",
          "style": "filled"
        },
        {
          "type": "button",
          "name": "Connect on LinkedIn",
          "link": "https://linkedin.com",
          "style": "outlined"
        }
      ]
    },
    {
      "name": "telemetry_dashboard",
      "style": "style_2",
      "elements": [
        {
          "type": "text",
          "text": "Production Cloud Telemetry & Metrics",
          "formatting": [
            {
              "phrase": "Production Cloud Telemetry & Metrics",
              "bold": true
            }
          ]
        },
        {
          "type": "embed_code",
          "height": 180,
          "code": "<div style=\"font-family: 'Segoe UI', system-ui, sans-serif; background: linear-gradient(135deg, #090d16 0%, #151d2f 100%); color: #f8fafc; padding: 24px; border-radius: 12px; border: 1px solid #1e293b; box-shadow: 0 10px 30px rgba(0,0,0,0.35);\"><div style=\"display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.08); padding-bottom:12px; margin-bottom:16px;\"><div style=\"display:flex; align-items:center; gap:8px;\"><span style=\"background:#0ea5e9; width:10px; height:10px; border-radius:50%; display:inline-block;\"></span><span style=\"font-size:16px; font-weight:700; letter-spacing:0.5px;\">SYSTEM CLOUD INFRASTRUCTURE</span></div><span style=\"background:rgba(16,185,129,0.15); color:#10b981; border:1px solid rgba(16,185,129,0.3); font-size:11px; padding:3px 12px; border-radius:9999px; font-weight:600;\">● 100% OPERATIONAL</span></div><div style=\"display:grid; grid-template-columns: repeat(3, 1fr); gap:14px;\"><div style=\"background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.05); padding:16px; border-radius:10px; text-align:center;\"><div style=\"font-size:26px; font-weight:800; color:#38bdf8;\">99.995%</div><div style=\"font-size:11px; color:#94a3b8; margin-top:4px; text-transform:uppercase; letter-spacing:0.5px;\">Availability SLA</div></div><div style=\"background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.05); padding:16px; border-radius:10px; text-align:center;\"><div style=\"font-size:26px; font-weight:800; color:#a855f7;\">&lt; 0.38ms</div><div style=\"font-size:11px; color:#94a3b8; margin-top:4px; text-transform:uppercase; letter-spacing:0.5px;\">P99 Edge Latency</div></div><div style=\"background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.05); padding:16px; border-radius:10px; text-align:center;\"><div style=\"font-size:26px; font-weight:800; color:#f43f5e;\">2.4M</div><div style=\"font-size:11px; color:#94a3b8; margin-top:4px; text-transform:uppercase; letter-spacing:0.5px;\">Events / Sec</div></div></div></div>"
        }
      ]
    },
    {
      "name": "architecture_highlights",
      "style": "style_1",
      "elements": [
        {
          "type": "divider"
        },
        {
          "type": "text",
          "text": "Core Architectural Competencies & Projects",
          "formatting": [
            {
              "phrase": "Core Architectural Competencies & Projects",
              "bold": true
            }
          ]
        },
        {
          "type": "side_by_side_text",
          "heading_left": "⚡ Cloud Architecture",
          "left_text": "Distributed Kubernetes clusters with multi-region failover and 99.995% availability SLA.",
          "heading_right": "🚀 AI Pipeline Engine",
          "right_text": "Sub-millisecond inference routing with autonomous real-time load balancing across edge nodes."
        },
        {
          "type": "collapsible",
          "title": "⚡ Distributed Autonomous Agent Orchestration",
          "content": "Engineered autonomous AI swarm architecture capable of code refactoring, self-healing Playwright browser automation, and continuous verification across multi-region clusters."
        },
        {
          "type": "collapsible",
          "title": "🌐 High-Throughput Microservice Fabric",
          "content": "Designed gRPC and WebSockets message brokers serving millions of concurrent connections with distributed Redis caching and automated horizontal pod autoscaling."
        },
        {
          "type": "spacer",
          "height": 40
        }
      ]
    },
    {
      "name": "connect_social",
      "style": "style_3",
      "elements": [
        {
          "type": "text",
          "text": "Connect with Alex Mercer",
          "formatting": [
            {
              "phrase": "Connect with Alex Mercer",
              "bold": true
            }
          ]
        },
        {
          "type": "social_links",
          "links": [
            "https://github.com",
            "https://linkedin.com",
            "https://x.com",
            "https://youtube.com"
          ]
        }
      ]
    }
  ],
  "footer": {
    "text": "© 2026 Alex Mercer • Autonomous Systems & Cloud Architecture. Built with Google Sites Automation.",
    "style": "style_3"
  }
}
```

### B. `maths540_variant_modern.json`

```json
{
  "site_name": "Vijay Hiremath | Linear Algebra",
  "theme": {
    "name": "vision",
    "color_index": 0,
    "font_style": "classic"
  },
  "header": {
    "title": "VIJAY HIREMATH\nLinear Algebra & AI Systems",
    "type": "banner"
  },
  "sections": [
    {
      "name": "about_me",
      "shade": "style_1",
      "elements": [
        {
          "type": "table_of_contents"
        },
        {
          "type": "side_by_side_text",
          "heading_left": "👨‍💻 About Me",
          "left_text": "I am Vijay Hiremath, a student based in Hubli, Karnataka with a strong focus on AI/ML, system programming, and mathematical logic. I learn by building practical projects and debugging real-world systems, going beyond pure theory.",
          "heading_right": "🎯 Core Focus & Philosophy",
          "right_text": "Specializing in linear algebra foundations for machine learning: transforming vectors, matrix system operators, orthogonality, and singular value decomposition into scalable code."
        },
        {
          "type": "button",
          "name": "Explore Mini Project",
          "link": "https://sites.google.com/kletech.ac.in/maths540/mini-project",
          "style": "filled"
        },
        {
          "type": "button",
          "name": "View Course Chapters",
          "link": "https://sites.google.com/kletech.ac.in/maths540/home",
          "style": "outlined"
        }
      ]
    },
    {
      "name": "campus_showcase",
      "shade": "style_2",
      "elements": [
        {
          "type": "text",
          "text": "KLE Technological University Campus",
          "formatting": [
            {
              "phrase": "KLE Technological University Campus",
              "bold": true
            }
          ]
        },
        {
          "type": "image",
          "path": "collapsible_multi_success.png",
          "aspect_ratio": "uncrop",
          "alt": "KLE Technological University Campus",
          "caption": "KLE Technological University - Hubli, Karnataka"
        }
      ]
    },
    {
      "name": "strengths_and_hobbies",
      "shade": "style_1",
      "elements": [
        {
          "type": "divider"
        },
        {
          "type": "side_by_side_text",
          "heading_left": "⚡ Personal Strengths",
          "left_text": "• Strong logical and analytical thinking with solid foundation in mathematics.\n• Hands-on problem solver who learns by building projects.\n• High curiosity in backend development, AI/ML, and system architecture.\n• Persistent, resilient, and goal-oriented with focus on real-world impact.",
          "heading_right": "🚀 Hobbies & Interests",
          "right_text": "• Coding and developing software in backend systems and AI/ML.\n• Solving mathematical and logic puzzles to sharpen analytical reasoning.\n• Exploring developer tools, participating in hackathons, and reading tech books.\n• Gaming, movies, and traveling across new places."
        },
        {
          "type": "collapsible",
          "title": "📚 Course Chapters Breakdown (CH 1 – CH 7)",
          "content": "• CH 1: Data as Vectors — Representation, norms, and distance metrics.\n• CH 2: Matrices as System Operators — Linear transformations.\n• CH 3: Solving Systems of Linear Equations — Gaussian elimination and rank.\n• CH 4: Vector Spaces — Subspaces, basis, and dimension.\n• CH 5: Orthogonality — Projections and Gram-Schmidt.\n• CH 6: Eigenvectors & Eigenvalues — Spectral theorem and diagonalization.\n• CH 7: Singular Value Decomposition (SVD) — Low-rank approximation."
        },
        {
          "type": "spacer",
          "height": 40
        }
      ]
    },
    {
      "name": "connect_footer",
      "shade": "style_3",
      "elements": [
        {
          "type": "text",
          "text": "Connect with Vijay Hiremath",
          "formatting": [
            {
              "phrase": "Connect with Vijay Hiremath",
              "bold": true
            }
          ]
        },
        {
          "type": "social_links",
          "links": [
            "https://github.com",
            "https://linkedin.com",
            "https://x.com",
            "https://youtube.com"
          ]
        }
      ]
    }
  ],
  "pages": [
    {
      "name": "Chapters",
      "header": {
        "title": "Linear Algebra Course Chapters",
        "type": "banner"
      },
      "sections": [
        {
          "name": "chapters_index",
          "shade": "style_1",
          "elements": [
            {
              "type": "text",
              "text": "Comprehensive lecture notes and code implementations for Linear Algebra (MATHS 540)."
            }
          ]
        }
      ],
      "subpages": [
        {
          "name": "CH 1 - Vectors",
          "header": {
            "title": "Chapter 1: Data as Vectors",
            "type": "banner"
          }
        },
        {
          "name": "CH 2 - Matrices",
          "header": {
            "title": "Chapter 2: Matrices as Operators",
            "type": "banner"
          }
        },
        {
          "name": "CH 7 - SVD",
          "header": {
            "title": "Chapter 7: Singular Value Decomposition",
            "type": "banner"
          }
        }
      ]
    },
    {
      "name": "Mini Project",
      "header": {
        "title": "Linear Algebra Applied Mini Project",
        "type": "banner"
      },
      "sections": [
        {
          "name": "project_overview",
          "shade": "style_2",
          "elements": [
            {
              "type": "text",
              "text": "Practical implementation of matrix decomposition algorithms in AI and data compression."
            }
          ]
        }
      ]
    }
  ],
  "footer": {
    "text": "© 2026 Vijay Hiremath • KLE Technological University. Built with Google Sites Automation.",
    "style": "style_3"
  }
}
```

---

## 5. Directory Structure (`tree -L 2`)

```
.
|-- README.md
|-- __pycache__
|   |-- collapsible.cpython-313.pyc
|   |-- content_blocks.cpython-313.pyc
|   |-- elements.cpython-313.pyc
|   |-- function_based.cpython-313.pyc
|   |-- pages.cpython-313.pyc
|   |-- site_builder.cpython-313.pyc
|   |-- test_collapsible_text.cpython-313.pyc
|   `-- test_elements.cpython-313.pyc
|-- browser-data
|   |-- BrowserMetrics
|   |-- Default
|   |-- DeferredBrowserMetrics
|   |-- Dictionaries
|   |-- GPUPersistentCache
|   |-- Last Version
|   |-- Local State
|   |-- NativeMessagingHosts
|   |-- Profile 1
|   |-- Safe Browsing
|   |-- Variations
|   |-- component_crx_cache
|   |-- extensions_crx_cache
|   |-- first_party_sets.db
|   |-- first_party_sets.db-journal
|   `-- segmentation_platform
|-- browser_data
|   |-- Default
|   |-- GPUPersistentCache
|   |-- Last Version
|   |-- Local State
|   |-- NativeMessagingHosts
|   |-- Safe Browsing
|   |-- Variations
|   |-- component_crx_cache
|   |-- extensions_crx_cache
|   |-- first_party_sets.db
|   |-- first_party_sets.db-journal
|   `-- segmentation_platform
|-- collapsible.py
|-- collapsible_creation_forensic.png
|-- collapsible_forensic.py
|-- collapsible_multi_success.png
|-- collapsible_multi_test.png
|-- content_blocks.py
|-- content_blocks_menu.png
|-- elements.py
|-- font_tests.py
|-- function_based.py
|-- google_profile
|   |-- BrowserMetrics-spare.pma
|   |-- Default
|   |-- GPUPersistentCache
|   |-- Last Version
|   |-- Local State
|   |-- NativeMessagingHosts
|   |-- Safe Browsing
|   |-- Variations
|   |-- component_crx_cache
|   |-- extensions_crx_cache
|   |-- first_party_sets.db
|   |-- first_party_sets.db-journal
|   `-- segmentation_platform
|-- maths540_variant_modern.json
|-- pages.py
|-- portfolio.json
|-- renderer
|   |-- __init__.py
|   |-- __pycache__
|   |-- builder.py
|   |-- buttons.py
|   |-- embeds.py
|   |-- footer.py
|   |-- header.py
|   |-- images.py
|   |-- pages.py
|   |-- sections.py
|   |-- text.py
|   |-- themes.py
|   `-- widgets.py
|-- research
|   |-- buttons.md
|   |-- embeds.md
|   |-- footer.md
|   |-- header.md
|   |-- images.md
|   |-- pages.md
|   |-- rpc-notes.md
|   |-- sections.md
|   |-- text.md
|   `-- themes.md
|-- scratch
|   |-- demo_site_screenshot.png
|   |-- extracted_demo_site.json
|   |-- inspect_demo_site.py
|   `-- test_content_block_2.py
|-- site_builder.py
|-- site_schema.json
|-- test.json
|-- test_collapsible_text.py
|-- test_content_blocks.py
|-- test_elements.py
`-- test_styles.py

34 directories, 71 files
```

---

## 6. Project Documentation & Quickstart (`README.md`)

```markdown
# Google Sites Automation Suite

A production-grade, end-to-end automation framework for Google Sites built with Playwright and Python.

## 🚀 Overview of Supported Elements

Apart from the previously automated elements (**Text Box**, **Collapsible Group**, and **Content Blocks 1–6**), the suite now fully automates all other core elements in Google Sites:

| Element | Description | Module | Key Functions |
|---|---|---|---|
| **Buttons** | CTA buttons (Filled, Outlined, Text), custom labels, links, editing, deletion | `renderer/buttons.py` | `insert_button`, `set_button_style`, `edit_button`, `delete_button` |
| **Embeds** | Embed by URL (web pages) & Embed by Code (HTML, CSS, JS widgets, iframes) | `renderer/embeds.py` | `insert_embed_url`, `insert_embed_code`, `delete_embed` |
| **Images** | Standalone image uploads, Crop/Uncrop, Alt text (SEO/a11y), captions, links | `renderer/images.py` | `insert_image_upload`, `toggle_image_crop`, `set_image_alt_text`, `add_image_caption` |
| **Sections & Dividers** | Dividers, Spacers, Section Palette Styles (Style 1, 2, 3, Image bg), Duplication | `renderer/sections.py` | `insert_divider`, `insert_spacer`, `set_section_background`, `duplicate_section` |
| **Header & Banner** | Page Title, Header Types (Banner, Cover, Large banner, Title only), Banner Image, Site Name | `renderer/header.py` | `set_page_title`, `set_header_type`, `change_header_image`, `set_site_name` |
| **Footer** | Global Site Footer, Typography, Footer Background Styles (1, 2, 3), Page Visibility | `renderer/footer.py` | `add_footer`, `edit_footer`, `set_footer_style`, `toggle_footer_visibility_on_page` |
| **Widgets** | Social Links bar, Table of Contents, Image Carousel, YouTube, Google Maps | `renderer/widgets.py` | `insert_social_links`, `insert_table_of_contents`, `insert_image_carousel`, `insert_youtube`, `insert_map` |
| **Themes** | Theme presets (Simple, Aristotle, Vision, etc.), custom hex accent colors, font styles | `renderer/themes.py` | `select_theme`, `set_theme_color`, `set_theme_font_style` |
| **Pages & Subpages** | Top-level pages, nested subpage hierarchy, navigation, renaming, deletion | `pages.py` | `create_page`, `create_subpage`, `navigate_to_page`, `get_all_pages` |
| **Content Blocks** | All 6 pre-built layout blocks, image uploading, tile movement, text/image alignment | `content_blocks.py` | `insert_layout_1` through `6`, `move_text_box`, `move_image_box`, `align_text` |
| **Text & Typography** | Rich text formatting, substring selection, bold, italic, underline, fonts, sizes, colors | `renderer/text.py` | `insert_text`, `format_phrase`, `select_text` |

---

## 📂 Architecture

```
google-sites-automation/
├── renderer/                     # Modular element automation packages
│   ├── __init__.py               # Unified package exports
│   ├── buttons.py                # Buttons automation (Filled, Outlined, Text)
│   ├── embeds.py                 # Embed by URL & custom HTML/JS code
│   ├── images.py                 # Standalone images (Upload, Alt text, Crop)
│   ├── sections.py               # Sections, Dividers, Spacers & Backgrounds
│   ├── header.py                 # Page Title, Header Types & Site Branding
│   ├── footer.py                 # Global Site Footer & Page Visibility
│   ├── widgets.py                # Social Links, TOC, Carousel, YouTube, Maps
│   ├── themes.py                 # Theme selection, Color presets & Hex
│   ├── text.py                   # Typography formatting engine
│   └── pages.py                  # Page hierarchy automation
├── research/                     # Technical reverse-engineering & DOM selectors
│   ├── buttons.md
│   ├── embeds.md
│   ├── footer.md
│   ├── header.md
│   ├── images.md
│   ├── pages.md
│   ├── sections.md
│   ├── text.md
│   └── themes.md
├── elements.py                   # Master end-to-end elements showcase
├── test_elements.py              # Modular test suite for verifying elements
├── content_blocks.py             # Dedicated Content Blocks automation
├── collapsible.py                # Dedicated Collapsible Groups automation
└── pages.py                      # Dedicated Pages & Subpages automation
```

---

## 💻 Quickstart & Running Automation

### 1. Run the Full Elements Suite
Executes a complete, sequenced automation generating a modern showcase page with headers, TOC, text, CTA buttons, custom HTML widgets, social links, dividers, spacers, and styled footers:
```bash
./.venv/bin/python elements.py
```

### 2. Run the JSON Site Builder
You can generate a complete, beautifully designed Google Site from any structured JSON definition file using `site_builder.py`:
```bash
# Build using the included portfolio template
./.venv/bin/python site_builder.py --json portfolio.json

# Or run via elements.py CLI
./.venv/bin/python elements.py --json portfolio.json

# Run in headless mode (optional)
./.venv/bin/python site_builder.py --json portfolio.json --headless
```

### 3. Test Individual Element Modules
You can test specific element automations using `test_elements.py`:
```bash
# Test Buttons
./.venv/bin/python test_elements.py --element button

# Test Embeds (HTML code / URL)
./.venv/bin/python test_elements.py --element embed

# Test Sections, Dividers, and Spacers
./.venv/bin/python test_elements.py --element section

# Test Header & Banner
./.venv/bin/python test_elements.py --element header

# Test Footer
./.venv/bin/python test_elements.py --element footer

# Test Interactive Widgets (Social Links, TOC)
./.venv/bin/python test_elements.py --element widgets
```

---

## 📋 JSON Site Specification Format

The JSON engine accepts declarative definitions with the following structure:

```json
{
  "site_name": "My Portfolio",
  "theme": {
    "name": "vision",
    "color_index": 0,
    "font_style": "classic"
  },
  "header": {
    "title": "Welcome to My Site",
    "type": "banner"
  },
  "sections": [
    {
      "name": "hero_section",
      "style": "style_1",
      "elements": [
        { "type": "table_of_contents" },
        {
          "type": "text",
          "text": "Building distributed AI pipelines.",
          "formatting": [
            { "phrase": "distributed AI pipelines", "bold": true, "color": "blue" }
          ]
        },
        {
          "type": "button",
          "name": "View Projects",
          "link": "https://github.com",
          "style": "filled"
        }
      ]
    },
    {
      "name": "metrics_section",
      "style": "style_2",
      "elements": [
        {
          "type": "embed_code",
          "code": "<div style='color:white;'>Custom Telemetry Widget</div>"
        }
      ]
    },
    {
      "name": "faq_section",
      "style": "style_1",
      "elements": [
        {
          "type": "collapsible",
          "title": "⚡ Distributed Architecture",
          "content": "Description of architecture..."
        },
        { "type": "spacer", "height": 40 }
      ]
    },
    {
      "name": "social_section",
      "style": "style_3",
      "elements": [
        {
          "type": "social_links",
          "links": [
            "https://github.com",
            "https://linkedin.com",
            "https://x.com"
          ]
        }
      ]
    }
  ],
  "footer": {
    "text": "© 2026 My Portfolio. Built with Google Sites Automation.",
    "style": "style_3"
  }
}
```
