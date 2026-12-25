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
from renderer.widgets import insert_social_links, insert_table_of_contents, insert_image_carousel, insert_youtube, insert_map
from renderer.themes import select_theme, set_theme_color, set_theme_font_style
from renderer.text import insert_text, insert_text_in_empty_space, insert_side_by_side_text, format_phrase
from renderer.pages import create_page, create_subpage, navigate_to_page
import collapsible as collapsible_mod
from content_blocks import insert_content_block


def wait(page, ms=400):
    page.wait_for_timeout(ms)


def dismiss_stray_popups(page):
    """Dismiss any stray Google Bar, account switcher, or leftover modal dialogs that might intercept pointer events."""
    try:
        # Dismiss Google Bar / Account popups
        popup = page.locator('div.gb_Sa, iframe[name="account"], div.Vt91Id, div.QSj8ac:visible').first
        if popup.count() > 0 and popup.is_visible():
            page.keyboard.press("Escape")
            page.wait_for_timeout(200)

        # Dismiss any open Material dialogs / scrims using close button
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


def open_google_sites(page, timeout=40, site_url=None):
    """
    Open Google Sites editor with intelligent state detection and zero unnecessary delays.
    Handles:
      1. If site_url is provided -> navigates directly to site_url
      2. Already in editor -> immediate return
      3. On dashboard -> clicks Blank site template to create fresh site
      4. On other URL -> navigates to dashboard then clicks Blank site
    """
    print("=" * 75)
    print("INITIALIZING GOOGLE SITES EDITOR")
    if site_url:
        print(f"   Target Site URL: {site_url}")
    print("=" * 75)

    tb_btn = page.locator('[role="menuitem"][aria-label="Text box"], [aria-label="Text box"], [role="tab"]:has-text("Insert")')
    
    # 1. If a specific site URL is provided, navigate directly to it
    if site_url:
        if page.url != site_url and "/edit" not in page.url:
            print(f"👉 Navigating to target Google Site: {site_url}...")
            try:
                page.goto(site_url, wait_until="domcontentloaded", timeout=30000)
            except Exception as e:
                print(f"⚠️ Navigation notice: {e}")
            page.wait_for_timeout(2000)

    if tb_btn.count() > 0 and tb_btn.first.is_visible():
        print(f"✅ Editor already open | URL: {page.url}\n")
        return

    # If not on Sites editor and no specific site_url given, navigate to dashboard
    if "/edit" not in page.url and not site_url:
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

        # Check if editor is loaded
        if tb_btn.count() > 0 and tb_btn.first.is_visible():
            page.wait_for_timeout(400)
            print(f"✅ Google Sites Editor Ready | URL: {page.url}\n")
            return

        # Check if on accounts sign-in
        if "accounts.google.com" in current_url:
            print("⚠️ Google Account login detected. Please complete sign-in in the open browser window...")
            page.wait_for_timeout(3000)
            # Reset timeout to allow the user ample time for credentials and 2FA
            start_time = time.time()
            continue

        # If on dashboard and haven't clicked blank yet (only when no specific site_url requested)
        if not site_url and "/edit" not in current_url and not clicked_blank:
            blank_tile = page.locator("div.docs-homescreen-templates-templateview-showcase:visible").first
            if blank_tile.count() > 0 and blank_tile.is_visible():
                print("👉 Creating new site from dashboard template...")
                blank_tile.click()
                clicked_blank = True
                page.wait_for_timeout(3000)
                continue

        page.wait_for_timeout(1000)

    # Final check if editor elements appeared
    if tb_btn.count() > 0 and tb_btn.first.is_visible():
        print(f"✅ Google Sites Editor Ready | URL: {page.url}\n")
        return

    print(f"\n⚠️ Editor not detected within {timeout}s.")
    try:
        input("👉 Please complete login or open the Google Sites editor in the browser, then press Enter to continue...")
    except (KeyboardInterrupt, EOFError):
        pass
    tb_btn.first.wait_for(state="visible", timeout=60000)
    print(f"✅ Google Sites Editor Ready | URL: {page.url}\n")


def build_site_from_json(page, site_data: Dict[str, Any]) -> bool:
    """
    Master generator function: renders a full Google Site from a JSON configuration dict.
    
    Args:
        page: Playwright Page connected to active Google Sites editor
        site_data: Dictionary conforming to the site builder schema
        
    Returns:
        True if site generation completed successfully.
    """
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
        # Find the last tile on canvas and place text box beside it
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

    elif el_type == "content_block":
        layout_name = el_def.get("layout", "image_caption")
        # Map semantic layout names to content_blocks.py layout keys
        layout_map = {
            "image_caption": 1,
            "two_column_image_caption": 2,
            "three_images": 3,
            "three_column_image_caption": 4,
            "two_column_image_side_caption": 5,
            "four_column_image_caption": 6,
        }
        layout_id = layout_map.get(layout_name, layout_name)

        if layout_id == 1:
            heading = el_def.get("heading")
            body = el_def.get("body")
            image_path = el_def.get("image_path") or el_def.get("path")
            insert_content_block(page, 1, heading=heading, body=body, image_path=image_path)
        elif layout_id == 3:
            raw_items = el_def.get("items", [])
            image_paths = [it.get("image_path", it.get("path")) for it in raw_items if it.get("image_path") or it.get("path")]
            insert_content_block(page, 3, image_paths=image_paths)
        else:
            raw_items = el_def.get("items", [])
            items = []
            for it in raw_items:
                items.append({
                    "heading": it.get("heading"),
                    "body": it.get("body"),
                    "caption": it.get("body") or it.get("caption"),
                    "image_path": it.get("image_path") or it.get("path"),
                })
            insert_content_block(page, layout_id, items=items)

    elif el_type == "youtube":
        url = el_def.get("url", "")
        if url:
            insert_youtube(page, url)

    elif el_type == "map":
        query = el_def.get("query", "")
        if query:
            insert_map(page, query)

    elif el_type == "image_carousel":
        images = el_def.get("images", [])
        if images:
            insert_image_carousel(
                page,
                image_paths=images,
                auto_start=el_def.get("auto_start", True),
                speed=el_def.get("speed", "medium"),
                show_dots=el_def.get("show_dots", True),
            )

    else:
        print(f"  ⚠️ Unknown element type: '{el_type}'")
