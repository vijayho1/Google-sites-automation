"""
Google Sites Interactive Widgets Automation Module
==================================================
Automates rich media and interactive widgets in Google Sites:
1. Social Links (GitHub, LinkedIn, Twitter/X, YouTube, Email icons and URLs)
2. Table of Contents (Auto-indexing heading structure with indentation)
3. Image Carousel (Multi-image slider with auto-cycle and transition speeds)
4. YouTube Video Embed (Direct URL or search query video player)
5. Google Map Embed (Interactive location pin / map view)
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
# SOCIAL LINKS
# ==============================================================================

def insert_social_links(page, links=None, size="medium", shape="circle", style="outline"):
    """
    Insert a Social Links bar into the Google Sites canvas.
    
    Args:
        page: Playwright Page
        links: List of URL strings or dicts: [{'url': 'https://github.com/...'}, ...]
        size: 'small', 'medium', or 'large'
        shape: 'circle' or 'square'
        style: 'outline' or 'filled'
    """
    if links is None:
        links = [
            "https://github.com",
            "https://linkedin.com",
            "https://x.com"
        ]

    print(f"\n🌐 Inserting Social Links ({len(links)} links)")
    open_insert_tab(page)

    sl_btn = page.locator(
        '[role="menuitem"][aria-label="Social links"], '
        'div[role="menuitem"]:has-text("Social links"), '
        '[aria-label="Social links"]'
    ).first

    sl_btn.scroll_into_view_if_needed()
    sl_btn.click()
    wait(page, 600)

    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=6000)

    try:
        # Fill each link input
        for i, link_item in enumerate(links):
            url_str = link_item if isinstance(link_item, str) else link_item.get("url", "")
            inputs = dialog.locator('input[aria-label*="Link"], input[placeholder*="Link"], input[type="text"]')
            
            # If we need another row, click 'Add link'
            if i >= inputs.count():
                add_link_btn = dialog.locator('button:has-text("Add link"), [role="button"]:has-text("Add link")').first
                if add_link_btn.count() > 0 and add_link_btn.is_visible():
                    add_link_btn.click()
                    wait(page, 300)
                    inputs = dialog.locator('input[aria-label*="Link"], input[placeholder*="Link"], input[type="text"]')

            if i < inputs.count():
                curr_input = inputs.nth(i)
                curr_input.click()
                curr_input.fill(url_str)
                curr_input.press("Tab")
                wait(page, 150)

        # Click visible Insert button
        insert_btn = dialog.locator(
            '[role="button"]:has-text("Insert"):visible, '
            'button:has-text("Insert"):visible'
        ).last

        insert_btn.click()
        try:
            dialog.wait_for(state="hidden", timeout=4000)
        except Exception:
            page.keyboard.press("Enter")

        wait(page, 800)
        print("✅ Social Links inserted successfully")
        sections = page.locator("section")
        return sections.last if sections.count() > 0 else None

    except Exception as e:
        print(f"⚠️ Error in insert_social_links: {e}, closing dialog...")
        page.keyboard.press("Escape")
        wait(page, 400)
        raise e


# ==============================================================================
# TABLE OF CONTENTS
# ==============================================================================

def insert_table_of_contents(page):
    """
    Insert an auto-generating Table of Contents element onto the canvas.
    """
    print("\n📑 Inserting Table of Contents")
    open_insert_tab(page)

    toc_item = page.locator(
        '[role="menuitem"][aria-label="Table of contents"], '
        'div[role="menuitem"]:has-text("Table of contents"), '
        '[aria-label="Table of contents"]'
    ).first

    toc_item.scroll_into_view_if_needed()
    toc_item.click()
    wait(page, 1200)

    print("✅ Table of Contents inserted successfully")
    sections = page.locator("section")
    return sections.last if sections.count() > 0 else None


# ==============================================================================
# IMAGE CAROUSEL
# ==============================================================================

def insert_image_carousel(page, image_paths, auto_start=True, speed="medium", show_dots=True):
    """
    Insert an Image Carousel slider with multiple images.
    
    Args:
        page: Playwright Page
        image_paths: List of file paths to at least 2 images
        auto_start: Whether carousel auto-cycles
        speed: 'slow', 'medium', or 'fast'
        show_dots: Show indicator dots
    """
    if len(image_paths) < 2:
        raise ValueError("Image carousel requires at least 2 images.")

    print(f"\n🎠 Inserting Image Carousel with {len(image_paths)} images")
    open_insert_tab(page)

    carousel_item = page.locator(
        '[role="menuitem"][aria-label="Image carousel"], '
        'div[role="menuitem"]:has-text("Image carousel"), '
        '[aria-label="Image carousel"]'
    ).first

    carousel_item.scroll_into_view_if_needed()
    carousel_item.click()
    wait(page, 800)

    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=7000)

    # Click '+' or 'Add images' button inside carousel dialog
    add_btn = dialog.locator(
        '[role="button"][aria-label*="Add"], '
        'button:has-text("Add"), '
        'div[aria-label*="Add image"]'
    ).first

    if add_btn.count() > 0 and add_btn.is_visible():
        add_btn.click()
        wait(page, 300)
        upload_opt = page.locator('[role="menuitem"]:has-text("Upload image"), div:has-text("Upload")').first
        abs_paths = [os.path.abspath(p) for p in image_paths]
        with page.expect_file_chooser(timeout=7000) as fc_info:
            upload_opt.click()
        fc = fc_info.value
        fc.set_files(abs_paths)
        wait(page, 3000)

    # Click Insert in dialog
    insert_btn = dialog.locator('button:has-text("Insert"), [role="button"]:has-text("Insert")').first
    insert_btn.click()
    wait(page, 1500)

    print("✅ Image Carousel inserted successfully")
    sections = page.locator("section")
    return sections.last if sections.count() > 0 else None


# ==============================================================================
# YOUTUBE EMBED
# ==============================================================================

def insert_youtube(page, search_or_url):
    """
    Insert a YouTube video player embed.
    
    Args:
        page: Playwright Page
        search_or_url: Video URL or search query string
    """
    print(f"\n▶️ Inserting YouTube Video: '{search_or_url}'")
    open_insert_tab(page)

    yt_item = page.locator(
        '[role="menuitem"][aria-label="YouTube"], '
        'div[role="menuitem"]:has-text("YouTube"), '
        '[aria-label="YouTube"]'
    ).first

    yt_item.scroll_into_view_if_needed()
    yt_item.click()
    wait(page, 800)

    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=7000)

    # Search input inside dialog
    search_input = dialog.locator('input[type="text"], input[aria-label*="Search"]').first
    search_input.click()
    search_input.fill("")
    search_input.type(search_or_url, delay=20)
    page.keyboard.press("Enter")
    wait(page, 2000)

    # Select first search result
    result_card = dialog.locator('div[role="option"], li[role="option"], div.sO320c').first
    if result_card.count() > 0:
        result_card.click()
        wait(page, 500)

    # Click 'Select' button
    select_btn = dialog.locator('button:has-text("Select"), [role="button"]:has-text("Select")').first
    select_btn.click()
    wait(page, 1500)

    print("✅ YouTube video embedded successfully")
    sections = page.locator("section")
    return sections.last if sections.count() > 0 else None


# ==============================================================================
# GOOGLE MAP EMBED
# ==============================================================================

def insert_map(page, location_query):
    """
    Insert a Google Maps embed for a given location or address.
    
    Args:
        page: Playwright Page
        location_query: Address, city, or landmark (e.g. 'San Francisco, CA')
    """
    print(f"\n🗺️ Inserting Google Map for: '{location_query}'")
    open_insert_tab(page)

    map_item = page.locator(
        '[role="menuitem"][aria-label="Map"], '
        'div[role="menuitem"]:has-text("Map"), '
        '[aria-label="Map"]'
    ).first

    map_item.scroll_into_view_if_needed()
    map_item.click()
    wait(page, 800)

    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=7000)

    # Fill location search
    loc_input = dialog.locator('input[type="text"]').first
    loc_input.click()
    loc_input.fill("")
    loc_input.type(location_query, delay=20)
    page.keyboard.press("Enter")
    wait(page, 2000)

    # Click 'Select' button
    select_btn = dialog.locator('button:has-text("Select"), [role="button"]:has-text("Select")').first
    select_btn.click()
    wait(page, 1500)

    print(f"✅ Google Map for '{location_query}' embedded successfully")
    sections = page.locator("section")
    return sections.last if sections.count() > 0 else None
