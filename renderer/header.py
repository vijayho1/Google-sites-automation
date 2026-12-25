"""
Google Sites Header & Banner Automation Module
==============================================
Automates page header, banner background, and site branding:
1. Setting and styling the Page Title text in the header banner
2. Changing Header Type:
   - 'Cover' (Full screen hero presentation)
   - 'Large banner' (Expanded banner height)
   - 'Banner' (Standard hero banner)
   - 'Title only' (Clean header without background image)
3. Changing Header Banner Image (Upload custom image or Reset to theme default)
4. Toggling Header Readability adjustment
5. Setting the Site Name / Site Branding at top left
6. Adding or replacing the Site Logo
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
import time
from renderer.text import type_text


def wait(page, ms=500):
    """Small wrapper around wait_for_timeout."""
    page.wait_for_timeout(ms)


def get_header_locator(page):
    """Locate the top header / hero banner section on the canvas (strictly avoiding Google account top bar)."""
    header = page.locator(
        'div[role="main"] div.Q21mpe:first-of-type, '
        'div.JN49ne div.Q21mpe:first-of-type, '
        'div.Q21mpe:first-of-type, '
        'div[role="main"] section:first-of-type, '
        'div.JN49ne section:first-of-type, '
        'section:first-of-type:not(#gb):not(.gb_Ta), '
        'div[data-is-header="true"]'
    ).first
    return header


def set_page_title(page, title_text):
    """
    Set the main page title in the header banner.
    
    Args:
        page: Playwright Page instance
        title_text: The new title text (e.g. 'Project Showcase', 'Welcome to Nexus')
    """
    print(f"\n🏷️ Setting Page Title to: '{title_text}'")
    
    # Locate title heading strictly within canvas hero banner container
    title_el = page.locator(
        'div.Q21mpe:first-of-type div.j6NFV, '
        'div.Q21mpe:first-of-type h1, '
        'div.Q21mpe:first-of-type [role="textbox"], '
        'div[role="main"] h1, '
        'div.JN49ne h1, '
        'h1:has-text("Your page title"), '
        'h1:not(#gb *):not(.gb_Ta *)'
    ).first

    if title_el.count() == 0 or not title_el.is_visible():
        # Hover canvas hero banner safely to reveal title
        header = get_header_locator(page)
        if header.count() > 0 and header.is_visible():
            header.hover()
            wait(page, 300)
            inner_edit = header.locator('div.j6NFV, [role="textbox"], h1').first
            if inner_edit.count() > 0:
                inner_edit.click(force=True)
                wait(page, 300)

    title_el = page.locator(
        'div.Q21mpe:first-of-type div.j6NFV, '
        'div.Q21mpe:first-of-type h1, '
        'div.Q21mpe:first-of-type [role="textbox"], '
        'div[role="main"] h1, '
        'h1:not(#gb *)'
    ).first

    if title_el.count() > 0 and title_el.is_visible():
        title_el.scroll_into_view_if_needed()
        title_el.click(force=True)
        wait(page, 200)

        # Clear existing text
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        wait(page, 100)

        # Type new title text realistically so it persists
        type_text(page, title_text)
        wait(page, 300)
        print(f"✅ Page Title updated to: '{title_text}'")
        return title_el

    print(f"⚠️ Could not locate Page Title element in header")
    return None


def set_header_type(page, header_type="banner"):
    """
    Change the header type display:
    'banner' | 'large_banner' | 'cover' | 'title_only'
    
    Args:
        page: Playwright Page instance
        header_type: 'cover', 'large_banner', 'banner', or 'title_only'
    """
    type_map = {
        "cover": "Cover",
        "large_banner": "Large banner",
        "banner": "Banner",
        "title_only": "Title only"
    }
    clean_type = header_type.lower().replace("-", "_").strip()
    if clean_type not in type_map:
        raise ValueError(f"Invalid header type '{header_type}'. Choose from {list(type_map.keys())}")

    target_label = type_map[clean_type]
    print(f"\n📐 Changing Header Type to: '{target_label}'")

    header = get_header_locator(page)
    if header.count() > 0 and header.is_visible():
        header.scroll_into_view_if_needed()
        header.hover()
        wait(page, 400)

    # Look for 'Header type' button strictly on canvas banner hover controls
    ht_btn = page.locator(
        'div.Q21mpe:first-of-type [role="button"]:has-text("Header type"), '
        'div[role="main"] [role="button"]:has-text("Header type"), '
        '[role="button"]:has-text("Header type"):not(#gb *):not(.gb_Ta *), '
        'button:has-text("Header type"):not(#gb *):not(.gb_Ta *)'
    ).first

    if ht_btn.count() > 0 and ht_btn.is_visible():
        ht_btn.click()
        wait(page, 500)

        # Select target type from popup menu / options
        opt = page.locator(
            f'[role="button"]:has-text("{target_label}"):not(#gb *), '
            f'div.U26fgb:has-text("{target_label}"):not(#gb *), '
            f'[role="menuitem"]:has-text("{target_label}"), '
            f'div:has-text("{target_label}"):visible'
        ).first

        if opt.count() > 0:
            opt.click(force=True)
            wait(page, 600)
            print(f"✅ Header type set to '{target_label}'")
            return True

    print(f"⚠️ Could not set header type to '{target_label}'")
    return False


def change_header_image(page, image_path=None, reset=False):
    """
    Change the header background image or reset it to theme default.
    
    Args:
        page: Playwright Page
        image_path: Path to custom banner image to upload
        reset: If True, resets banner image to theme default
    """
    header = get_header_locator(page)
    if header.count() > 0 and header.is_visible():
        header.scroll_into_view_if_needed()
        header.hover()
        wait(page, 400)

    if reset:
        print("\n🔄 Resetting Header Image to default")
        reset_btn = page.locator(
            'div.Q21mpe:first-of-type [role="button"]:has-text("Reset"), '
            'button:has-text("Reset"):not(#gb *), '
            '[role="button"]:has-text("Reset"):not(#gb *)'
        ).first
        if reset_btn.count() > 0 and reset_btn.is_visible():
            reset_btn.click()
            wait(page, 800)
            print("✅ Header image reset")
            return True
        return False

    if image_path:
        abs_path = os.path.abspath(image_path)
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"❌ Image file not found: {abs_path}")

        print(f"\n🖼️ Changing Header Image to: '{abs_path}'")
        img_btn = page.locator(
            'div.Q21mpe:first-of-type [role="button"]:has-text("Image"), '
            'button:has-text("Image"):not(#gb *), '
            '[role="button"]:has-text("Image"):not(#gb *)'
        ).first

        if img_btn.count() > 0 and img_btn.is_visible():
            img_btn.click()
            wait(page, 400)

            upload_item = page.locator('[role="menuitem"]:has-text("Upload"), div:has-text("Upload")').first
            with page.expect_file_chooser(timeout=7000) as fc_info:
                upload_item.click()
            fc = fc_info.value
            fc.set_files(abs_path)
            wait(page, 2000)
            print("✅ Header image uploaded successfully")
            return True

    return False


def set_site_name(page, site_name):
    """
    Set the site name / branding at top-left corner of the editor.
    Safely targets the document name input or canvas site name without triggering account popups.
    
    Args:
        page: Playwright Page
        site_name: Site branding name (e.g. 'Project Nexus AI')
    """
    print(f"\n🏢 Setting Site Name to: '{site_name}'")
    
    # Target Document Name in the top app bar (strictly excluding #gb account popups)
    doc_input = page.locator(
        'input[aria-label*="Document name" i]:not(#gb *), '
        'input[aria-label*="document title" i]:not(#gb *), '
        'input[aria-label*="Site name" i]:not(#gb *)'
    ).first

    if doc_input.count() > 0 and doc_input.is_visible():
        doc_input.click()
        wait(page, 150)
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        type_text(page, site_name)
        page.keyboard.press("Enter")
        wait(page, 400)
        print(f"✅ Site Name updated to '{site_name}'")
        return True

    # Fallback to canvas header site name placeholder
    canvas_placeholder = page.locator(
        'div.Q21mpe:first-of-type div:has-text("Enter site name"), '
        'div[role="main"] div:has-text("Enter site name")'
    ).first
    if canvas_placeholder.count() > 0 and canvas_placeholder.is_visible():
        canvas_placeholder.click()
        wait(page, 200)
        type_text(page, site_name)
        page.keyboard.press("Enter")
        wait(page, 400)
        print(f"✅ Site Name updated to '{site_name}'")
        return True

    print("⚠️ Could not locate Site Name input")
    return False
