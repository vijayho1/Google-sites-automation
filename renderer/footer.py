"""
Google Sites Footer Automation Module
=====================================
Automates site footer creation, text editing, and styling:
1. Adding a global site footer ('Add footer' action at bottom of page)
2. Editing footer content and typography (copyright, legal links, disclaimers)
3. Styling footer background palette:
   - Style 1 (Regular)
   - Style 2 (Emphasis 1)
   - Style 3 (Emphasis 2 / Theme accent)
4. Toggling footer visibility on individual pages ('Hide footer on this page')
5. Deleting footer
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import time
from renderer.text import type_text


def wait(page, ms=500):
    """Small wrapper around wait_for_timeout."""
    page.wait_for_timeout(ms)


def get_footer_locator(page):
    """Find the footer element or section on the canvas."""
    footer = page.locator(
        'footer, '
        'section:has([aria-label*="footer" i]), '
        'div.Q21mpe:has([aria-label*="footer" i]), '
        'section[aria-label*="footer" i], '
        'div[role="contentinfo"], '
        'section:last-of-type, '
        'div.Q21mpe:last-of-type'
    ).last
    return footer


def add_footer(page, footer_text="© 2026 Project Nexus. All rights reserved."):
    """
    Create a site footer and write initial content.
    
    Args:
        page: Playwright Page instance
        footer_text: Text content to write into footer
        
    Returns:
        Locator for the footer textbox or footer container.
    """
    print(f"\n🦶 Adding Site Footer: '{footer_text}'")

    # Scroll to the bottom of the canvas
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    wait(page, 400)

    # Look for 'Add footer' button (case-insensitive)
    add_btn = page.locator(
        '[role="button"]:has-text("Add Footer"), '
        '[role="button"]:has-text("Add footer"), '
        'button:has-text("Add Footer"), '
        'button:has-text("Add footer"), '
        'div:has-text("Add Footer")[role="button"], '
        'div[aria-label*="Add footer" i]'
    ).first

    if not add_btn.is_visible():
        page.mouse.move(600, 750)
        wait(page, 300)

    if add_btn.count() > 0 and add_btn.is_visible():
        add_btn.click(force=True)
        wait(page, 800)
        # Google Sites automatically focuses the new footer editor on creation
        type_text(page, footer_text)
        wait(page, 400)
        print(f"✅ Footer created and text written: '{footer_text}'")
        return get_footer_locator(page)

    # Check if footer already exists and edit it
    footer = get_footer_locator(page)
    if footer.count() > 0 and footer.is_visible():
        print("  ℹ️ Footer already exists, updating text...")
        return edit_footer(page, footer_text)

    print("⚠️ Footer button not found or could not be activated")
    return None


def edit_footer(page, footer_text):
    """
    Update the text inside the footer.
    """
    print(f"\n✏️ Editing Footer Text: '{footer_text}'")
    footer = get_footer_locator(page)
    try:
        footer.scroll_into_view_if_needed(timeout=5000)
    except Exception:
        pass

    footer_editor = footer.locator('[contenteditable="true"][role="textbox"], .j6NFV, [role="textbox"]').first
    if footer_editor.count() > 0:
        footer_editor.click(force=True)
        wait(page, 200)
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        wait(page, 150)
        type_text(page, footer_text)
        wait(page, 400)
        print("✅ Footer text updated")
        return footer_editor

    print("⚠️ Could not focus footer text editor")
    return None


def set_footer_style(page, style="style_3"):
    """
    Set footer background style: 'style_1', 'style_2', or 'style_3'.
    """
    style_key = style.lower().strip()
    style_labels = {
        "style_1": "Style 1",
        "style_2": "Style 2",
        "style_3": "Style 3"
    }
    if style_key not in style_labels:
        raise ValueError(f"Invalid footer style '{style}'. Choose from {list(style_labels.keys())}")

    target_label = style_labels[style_key]
    print(f"\n🎨 Setting Footer Background Style to '{target_label}'")

    footer = get_footer_locator(page)
    try:
        footer.scroll_into_view_if_needed(timeout=5000)
        footer.hover()
        wait(page, 400)
    except Exception:
        pass

    palette_btn = footer.locator(
        '[aria-label*="Section colors" i], '
        '[aria-label*="Section background" i], '
        '[role="button"][aria-label*="colors" i]'
    ).first

    if not palette_btn.is_visible():
        palette_btn = page.locator('[aria-label="Section colors"]:visible').last

    if not palette_btn.is_visible():
        box = footer.bounding_box()
        if box:
            page.mouse.move(box["x"] + 20, box["y"] + 20)
            wait(page, 400)
            palette_btn = page.locator('[aria-label="Section colors"]:visible').last

    if palette_btn.count() > 0 and palette_btn.is_visible():
        palette_btn.click()
        wait(page, 500)

        opt = page.locator(
            f'[role="menuitem"]:has-text("{target_label}"), '
            f'[role="option"]:has-text("{target_label}"), '
            f'div:has-text("{target_label}"):visible'
        ).last
        if opt.count() > 0 and opt.is_visible():
            opt.click()
            wait(page, 500)
            print(f"✅ Footer style set to '{target_label}'")
            return True

    print(f"⚠️ Could not set footer style directly to '{target_label}'")
    return False


def toggle_footer_visibility_on_page(page):
    """
    Toggle 'Hide footer on this page' (eye icon) on the footer hover toolbar.
    """
    print("\n👁️ Toggling Footer Visibility on current page")
    footer = get_footer_locator(page)
    footer.scroll_into_view_if_needed()
    footer.hover()
    wait(page, 400)

    hide_btn = footer.locator(
        '[aria-label*="Hide footer"], '
        '[aria-label*="Show footer"], '
        'div[role="button"][aria-label*="footer"]'
    ).first

    if hide_btn.count() > 0 and hide_btn.is_visible():
        hide_btn.click()
        wait(page, 500)
        print("✅ Footer visibility toggled")
        return True

    return False
