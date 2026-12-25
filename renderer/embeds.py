"""
Google Sites Embeds Automation Module
=====================================
Automates embedding external content into Google Sites:
1. Embed by URL (web pages, live dashboards, Google Maps, widgets)
2. Embed by Code (raw HTML, CSS, JavaScript, interactive canvas, iframe widgets)
3. Discovering and selecting embedded iframes on canvas
4. Deleting and resizing embed containers
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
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


def insert_embed_url(page, url, whole_page=True):
    """
    Insert an embed block via URL into Google Sites.
    
    Args:
        page: Playwright Page instance
        url: External web URL to embed (e.g. 'https://en.wikipedia.org/wiki/Artificial_intelligence')
        whole_page: If True, selects 'Whole page' display when offered; otherwise 'Preview' card.
        
    Returns:
        Locator for the newly inserted embed container/section.
    """
    print(f"\n🌐 Inserting Embed by URL: '{url}'")
    open_insert_tab(page)

    embed_btn = page.locator(
        '[role="menuitem"][aria-label="Embed"], '
        'div[role="menuitem"]:has-text("Embed"), '
        'div.AQhHGe:has-text("Embed"), '
        '[aria-label="Embed"]'
    ).first

    embed_btn.scroll_into_view_if_needed()
    embed_btn.click()
    wait(page, 600)

    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=6000)

    try:
        # Ensure 'By URL' tab is active
        by_url_tab = dialog.locator('[role="tab"]:has-text("By URL"), [role="tab"][aria-label*="URL"]').first
        if by_url_tab.count() > 0 and by_url_tab.is_visible():
            by_url_tab.click()
            wait(page, 200)

        # Fill URL input
        url_input = dialog.locator('input[aria-label="URL"], input[type="text"], input[type="url"]').first
        url_input.click()
        url_input.fill(url)
        wait(page, 1200)  # Wait for Google Sites to fetch page metadata

        # If Google Sites offers "Whole page" vs "Preview" radio buttons, choose
        if whole_page:
            whole_page_option = dialog.locator(
                '[role="radio"]:has-text("Whole page"), '
                'label:has-text("Whole page"), '
                'div:has-text("Whole page")'
            ).first
            if whole_page_option.count() > 0 and whole_page_option.is_visible():
                whole_page_option.click()
                wait(page, 300)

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
        newest_embed = get_newest_embed(page)
        print(f"✅ Embed URL '{url}' inserted successfully")
        return newest_embed

    except Exception as e:
        print(f"⚠️ Error in insert_embed_url: {e}, closing dialog...")
        page.keyboard.press("Escape")
        wait(page, 400)
        raise e


def insert_embed_code(page, html_code, target_height=180):
    """
    Insert custom HTML/CSS/JavaScript code block via Embed Code into Google Sites.
    Automatically trims container height to fit content cleanly without dead empty space.
    
    Args:
        page: Playwright Page instance
        html_code: Raw HTML markup or script snippet
        target_height: Optional target height in px to trim container (default: 180px)
        
    Returns:
        Locator for the newly inserted embed container/section.
    """
    print(f"\n💻 Inserting Embed by HTML Code ({len(html_code)} chars)")
    open_insert_tab(page)

    embed_btn = page.locator(
        '[role="menuitem"][aria-label="Embed"], '
        'div[role="menuitem"]:has-text("Embed"), '
        '[aria-label="Embed"]'
    ).first

    embed_btn.scroll_into_view_if_needed()
    embed_btn.click()
    wait(page, 600)

    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=6000)

    try:
        # Click 'Embed code' tab
        embed_code_tab = dialog.locator(
            '[role="tab"]:has-text("Embed code"), '
            '[role="tab"][aria-label*="code"]'
        ).first
        embed_code_tab.click()
        wait(page, 300)

        # Find the code textarea or editor inside dialog
        code_area = dialog.locator('textarea, [role="textbox"], div[contenteditable="true"]').first
        code_area.click()
        wait(page, 150)

        # Fill via evaluate for speed and multiline preservation
        dialog.evaluate(
            """(dialog, code) => {
                const ta = dialog.querySelector('textarea');
                if (ta) {
                    ta.value = code;
                    ta.dispatchEvent(new Event('input', { bubbles: true }));
                    ta.dispatchEvent(new Event('change', { bubbles: true }));
                    return true;
                }
                const ed = dialog.querySelector('[contenteditable="true"], [role="textbox"]');
                if (ed) {
                    ed.innerText = code;
                    ed.dispatchEvent(new Event('input', { bubbles: true }));
                    return true;
                }
                return false;
            }""",
            html_code
        )
        wait(page, 400)

        # Click 'Next' button
        next_btn = dialog.locator(
            '[role="button"]:has-text("Next"):visible, '
            'button:has-text("Next"):visible'
        ).last
        next_btn.click()
        wait(page, 1000)

        # Click 'Insert' button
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
        newest_embed = get_newest_embed(page)
        print("✅ Embed Code inserted successfully into canvas")

        # Trim container height so widget content doesn't only occupy top 30%
        if target_height is not None:
            trim_embed_tile(page, newest_embed, target_height_px=target_height)

        return newest_embed

    except Exception as e:
        print(f"⚠️ Error in insert_embed_code: {e}, closing dialog...")
        page.keyboard.press("Escape")
        wait(page, 400)
        raise e


def trim_embed_tile(page, embed_locator, target_height_px=180):
    """
    Trim down the embed tile container height on the canvas to tightly fit its visible content,
    eliminating the huge default ~400-500px empty white space below widgets.
    """
    print(f"📐 Trimming Embed Container Height to ~{target_height_px}px")
    try:
        if not embed_locator.is_visible():
            embed_locator.scroll_into_view_if_needed(timeout=3000)
        embed_locator.click(force=True)
        wait(page, 400)

        box = embed_locator.bounding_box()
        if not box:
            print("  (Notice: could not obtain embed bounding box for trimming)")
            return False

        # If already trimmed or smaller than target, skip
        if box["height"] <= target_height_px + 20:
            print(f"  ℹ️ Embed height is already trimmed ({round(box['height'])}px)")
            return True

        start_x = box["x"] + box["width"] / 2
        start_y = box["y"] + box["height"] - 4  # bottom edge / resize handle
        target_y = box["y"] + target_height_px

        page.mouse.move(start_x, start_y)
        wait(page, 100)
        page.mouse.down()
        wait(page, 100)

        steps = 15
        for s in range(1, steps + 1):
            cur_y = start_y + (target_y - start_y) * (s / steps)
            page.mouse.move(start_x, cur_y)
            wait(page, 25)

        wait(page, 150)
        page.mouse.up()
        wait(page, 800)

        new_box = embed_locator.bounding_box()
        if new_box:
            print(f"✅ Embed container trimmed from {round(box['height'])}px down to {round(new_box['height'])}px")
        return True
    except Exception as e:
        print(f"  (Trim embed notice: {e})")
        return False


def get_all_embeds(page):
    """
    Find all embed / iframe components on the canvas.
    """
    return page.locator(
        'TILE:has(iframe), '
        'section:has(iframe), '
        'div[data-is-embed="true"], '
        'iframe[src*="googleusercontent.com"], '
        'iframe[data-embed-type]'
    )


def get_newest_embed(page):
    """
    Get the most recently inserted embed element.
    """
    embeds = get_all_embeds(page)
    if embeds.count() == 0:
        sections = page.locator("section")
        if sections.count() > 0:
            return sections.last
        raise Exception("❌ No embed container found on canvas")
    return embeds.last


def delete_embed(page, embed_locator):
    """
    Delete an embed block from the canvas.
    """
    print("🗑️ Deleting Embed Block")
    embed_locator.scroll_into_view_if_needed()
    embed_locator.click()
    wait(page, 500)

    delete_btn = page.locator(
        '[role="toolbar"] [aria-label*="Delete"], '
        '[role="toolbar"] [aria-label*="delete"], '
        '[role="toolbar"] [aria-label*="Remove"]'
    ).first

    if delete_btn.count() > 0 and delete_btn.is_visible():
        delete_btn.click()
        wait(page, 600)
        print("✅ Embed deleted")
        return True

    page.keyboard.press("Delete")
    wait(page, 500)
    print("✅ Embed deleted via keyboard")
    return True
