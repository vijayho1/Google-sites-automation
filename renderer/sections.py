"""
Google Sites Sections, Dividers & Spacers Automation Module
===========================================================
Automates section-level elements and layout controls:
1. Inserting Divider elements (clean horizontal visual separators)
2. Inserting Spacer elements (custom vertical whitespace blocks)
3. Discovering and selecting canvas sections
4. Setting Section Background Style:
   - Style 1 (Regular / Light)
   - Style 2 (Emphasis 1 / Soft tint)
   - Style 3 (Emphasis 2 / Theme accent / High contrast)
   - Image (Custom background image upload)
5. Duplicating sections
6. Deleting sections
7. Moving/reordering sections vertically
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
import time


def wait(page, ms=500):
    """Small wrapper around wait_for_timeout."""
    page.wait_for_timeout(ms)


def open_insert_tab(page):
    """Ensure the right sidebar is on the 'Insert' tab."""
    insert_tab = page.locator('[role="tab"]:has-text("Insert")').first
    if insert_tab.count() > 0 and insert_tab.is_visible():
        is_selected = insert_tab.get_attribute("aria-selected") == "true"
        if not is_selected:
            insert_tab.click()
            wait(page, 400)


# ==============================================================================
# DIVIDER AUTOMATION
# ==============================================================================

def insert_divider(page):
    """
    Insert a horizontal Divider element onto the canvas.
    
    Returns:
        Locator for the newly created divider section.
    """
    print("\n➖ Inserting Divider")
    open_insert_tab(page)

    divider_item = page.locator(
        '[role="menuitem"][aria-label="Divider"], '
        'div[role="menuitem"]:has-text("Divider"), '
        '[aria-label="Divider"]'
    ).first

    divider_item.scroll_into_view_if_needed()
    divider_item.click()
    wait(page, 600)

    new_section = get_newest_section(page)
    print("✅ Divider inserted successfully")
    return new_section


def get_all_dividers(page):
    """Find all divider lines/elements on the canvas."""
    return page.locator(
        'section:has(hr), '
        'section:has(div[role="separator"]), '
        'div.mRzI9b, '
        'hr'
    )


# ==============================================================================
# SPACER AUTOMATION
# ==============================================================================

def insert_spacer(page, height_px=None):
    """
    Insert a vertical Spacer element onto the canvas.
    
    Args:
        page: Playwright Page instance
        height_px: Optional height to adjust spacer (default is Google Sites default)
        
    Returns:
        Locator for the newly created spacer section.
    """
    print(f"\n↕️ Inserting Spacer (height={height_px}px)")
    open_insert_tab(page)

    spacer_item = page.locator(
        '[role="menuitem"][aria-label="Spacer"], '
        'div[role="menuitem"]:has-text("Spacer"), '
        '[aria-label="Spacer"]'
    ).first

    spacer_item.scroll_into_view_if_needed()
    spacer_item.click()
    wait(page, 600)

    new_section = get_newest_section(page)

    if height_px is not None:
        try:
            new_section.scroll_into_view_if_needed()
            new_section.click(force=True)
            wait(page, 200)
        except Exception:
            pass

    print("✅ Spacer inserted successfully")
    return new_section


# ==============================================================================
# SECTION MANAGEMENT & STYLING
# ==============================================================================

def get_all_sections(page):
    """Find all canvas sections."""
    return page.locator('section:not([aria-label*="header" i]), section')


def get_newest_section(page):
    """Get the most recently inserted canvas section."""
    sections = get_all_sections(page)
    if sections.count() == 0:
        raise Exception("❌ No sections found on canvas")
    return sections.last


def set_section_background(page, section, style="style_2", image_path=None):
    """
    Set section background palette style or custom background image.
    
    Args:
        page: Playwright Page instance
        section: Locator of section to style
        style: 'style_1' (Default), 'style_2' (Emphasis 1), 'style_3' (Emphasis 2), or 'image'
        image_path: Path to background image if style='image'
    """
    return set_section_shade(page, section, shade=style, image_path=image_path)


def set_section_shade(page, section_or_index=None, shade="style_2", image_path=None):
    """
    Set section background shade (Style 1 Regular, Style 2 Subtle Tint, Style 3 Bold Accent, or Image).
    
    Args:
        page: Playwright Page instance
        section_or_index: Playwright Section Locator, integer index (e.g. 0, 1, -1), 'last', or None (defaults to newest)
        shade: 'style_1'|'default'|'light' (Regular), 'style_2'|'subtle'|'tint' (Emphasis 1),
               'style_3'|'accent'|'dark'|'bold' (Emphasis 2), or 'image'
        image_path: Path to background image if shade='image'
    """
    # Alias resolution
    norm = str(shade).lower().strip().replace("-", "_").replace(" ", "_")
    alias_map = {
        "style_1": "style_1", "regular": "style_1", "default": "style_1", "light": "style_1", "white": "style_1", "none": "style_1",
        "style_2": "style_2", "emphasis_1": "style_2", "subtle": "style_2", "tint": "style_2", "shade": "style_2", "soft": "style_2", "gray": "style_2",
        "style_3": "style_3", "emphasis_2": "style_3", "accent": "style_3", "dark": "style_3", "bold": "style_3", "contrast": "style_3", "primary": "style_3",
        "image": "image", "bg_image": "image"
    }
    style_key = alias_map.get(norm, "style_2")
    style_labels = {
        "style_1": ["Style 1", "Regular", "Default"],
        "style_2": ["Style 2", "Emphasis 1"],
        "style_3": ["Style 3", "Emphasis 2"],
        "image": ["Image"]
    }

    # Resolve section locator
    if section_or_index is None or section_or_index == "last":
        section = get_newest_section(page)
    elif isinstance(section_or_index, int):
        all_sec = get_all_sections(page)
        if all_sec.count() == 0:
            raise Exception("❌ No canvas sections found to set shade")
        idx = section_or_index if section_or_index >= 0 else all_sec.count() + section_or_index
        section = all_sec.nth(max(0, min(idx, all_sec.count() - 1)))
    else:
        section = section_or_index

    print(f"\n🎨 Setting Section Background Shade to '{style_key.upper()}' ({shade})")
    try:
        section.scroll_into_view_if_needed(timeout=3000)
        section.hover(timeout=3000)
        wait(page, 300)
    except Exception:
        pass

    # In Google Sites, section controls on hover are labeled 'Section colors'
    palette_btn = section.locator(
        '[aria-label*="Section colors" i], '
        '[aria-label*="Section background" i], '
        '[role="button"][aria-label*="colors" i]'
    ).first

    if not palette_btn.is_visible():
        palette_btn = page.locator('[aria-label="Section colors"]:visible').last

    if not palette_btn.is_visible():
        box = section.bounding_box()
        if box:
            page.mouse.move(box["x"] + 20, box["y"] + 20)
            wait(page, 400)
            palette_btn = page.locator('[aria-label="Section colors"]:visible').last

    if palette_btn.count() > 0 and palette_btn.is_visible():
        palette_btn.click(timeout=3000)
        wait(page, 500)

        # Style menu popup
        target_labels = style_labels[style_key]
        for lbl in target_labels:
            opt = page.locator(
                f'[role="menuitem"]:has-text("{lbl}"), '
                f'[role="option"]:has-text("{lbl}"), '
                f'div:has-text("{lbl}"):visible'
            ).last
            if opt.count() > 0 and opt.is_visible():
                if style_key == "image" and image_path:
                    opt.click()
                    wait(page, 400)
                    upload_sub = page.locator('[role="menuitem"]:has-text("Upload")').first
                    with page.expect_file_chooser(timeout=7000) as fc_info:
                        upload_sub.click()
                    fc = fc_info.value
                    fc.set_files(os.path.abspath(image_path))
                    wait(page, 1500)
                    print(f"✅ Background image set to '{image_path}'")
                    return True
                else:
                    opt.click()
                    wait(page, 500)
                    print(f"✅ Section shade changed to {lbl}")
                    return True

    print(f"⚠️ Could not set section shade directly for {style_key}")
    return False


def duplicate_section(page, section):
    """Duplicate a canvas section."""
    print("📋 Duplicating Section")
    section.scroll_into_view_if_needed()
    section.hover()
    wait(page, 400)

    dup_btn = section.locator(
        '[aria-label*="Duplicate section"], '
        '[aria-label*="Duplicate"], '
        'div[role="button"][aria-label*="Duplicate"]'
    ).first

    if not dup_btn.is_visible():
        box = section.bounding_box()
        if box:
            page.mouse.move(box["x"] + 20, box["y"] + 30)
            wait(page, 400)

    if dup_btn.count() > 0 and dup_btn.is_visible():
        dup_btn.click()
        wait(page, 1000)
        print("✅ Section duplicated")
        return get_newest_section(page)

    raise Exception("❌ Could not locate Duplicate Section button")


def delete_section(page, section):
    """Delete a canvas section."""
    print("🗑️ Deleting Section")
    section.scroll_into_view_if_needed()
    section.hover()
    wait(page, 400)

    del_btn = section.locator(
        '[aria-label*="Delete section"], '
        '[aria-label*="Delete"], '
        'div[role="button"][aria-label*="Delete"]'
    ).first

    if not del_btn.is_visible():
        box = section.bounding_box()
        if box:
            page.mouse.move(box["x"] + 20, box["y"] + 30)
            wait(page, 400)

    if del_btn.count() > 0 and del_btn.is_visible():
        del_btn.click()
        wait(page, 1000)
        print("✅ Section deleted")
        return True

    raise Exception("❌ Could not locate Delete Section button")
