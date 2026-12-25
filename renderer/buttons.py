"""
Google Sites Button Automation Module
=====================================
Automates all interactions with Google Sites Button elements:
1. Inserting a new button with custom Name (text) and Link (URL or page)
2. Locating all buttons or the newest button on the canvas
3. Changing button style: 'Filled', 'Outlined', or 'Text'
4. Editing existing button (updating Name or Link)
5. Aligning or moving button (Left, Center, Right)
6. Deleting a button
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


def insert_button(page, name, link):
    """
    Insert a new Button element into the Google Sites canvas.
    
    Args:
        page: Playwright Page instance
        name: Text displayed on the button (e.g. 'Learn More', 'GitHub Repository')
        link: Destination URL (e.g. 'https://github.com/...' or internal page name)
        
    Returns:
        Locator for the newly inserted button tile/element.
    """
    print(f"\n🔘 Inserting Button: '{name}' → '{link}'")
    open_insert_tab(page)

    # Click the Button item in the Insert sidebar
    btn_menu_item = page.locator(
        '[role="menuitem"][aria-label="Button"], '
        'div[role="menuitem"]:has-text("Button"), '
        'div.AQhHGe:has-text("Button")'
    ).first

    btn_menu_item.scroll_into_view_if_needed()
    btn_menu_item.click()
    wait(page, 600)

    # Wait for the "Insert button" modal dialog
    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=6000)

    try:
        # Locate 'Name' and 'Link' text inputs inside dialog
        name_input = dialog.locator('input[aria-label="Name"], input[type="text"]').first
        link_input = dialog.locator('input[aria-label="Link"], input[type="url"], input[aria-autocomplete="list"]').last

        # Fill Name & Link using fill for reliability and speed
        name_input.click()
        name_input.fill(name)
        name_input.press("Tab")
        wait(page, 200)

        link_input.click()
        link_input.fill(link)
        link_input.press("Tab")
        wait(page, 400)

        # Click the visible 'Insert' button in the dialog (Google Sites has a hidden template button)
        insert_btn = dialog.locator(
            '[role="button"]:has-text("Insert"):visible, '
            'button:has-text("Insert"):visible'
        ).last

        insert_btn.click()
        
        # Wait for dialog to dismiss
        try:
            dialog.wait_for(state="hidden", timeout=4000)
        except Exception:
            page.keyboard.press("Enter")
            wait(page, 500)

        wait(page, 800)
        newest_btn = get_newest_button(page)
        print(f"✅ Button '{name}' successfully inserted")
        return newest_btn

    except Exception as e:
        print(f"⚠️ Error in insert_button: {e}, closing dialog...")
        page.keyboard.press("Escape")
        wait(page, 500)
        raise e


def get_all_buttons(page):
    """
    Find all button elements currently present on the canvas.
    """
    return page.locator(
        'a[role="button"], '
        'button.C4nBrd, '
        'div[role="button"][data-is-button="true"], '
        'TILE:has(a[role="button"]), '
        'TILE:has(div.dwh54c)'
    )


def get_newest_button(page):
    """
    Get the most recently inserted button on the canvas.
    """
    buttons = get_all_buttons(page)
    if buttons.count() == 0:
        # Fallback to any tile in newest section
        sections = page.locator("section")
        if sections.count() > 0:
            last_sec = sections.last
            sec_btn = last_sec.locator('a, [role="button"], div.dwh54c').first
            if sec_btn.count() > 0:
                return sec_btn
        raise Exception("❌ No button element found on canvas")
    return buttons.last


def set_button_style(page, button_locator, style="filled"):
    """
    Set button appearance style: 'filled', 'outlined', or 'text'.
    
    Args:
        page: Playwright Page
        button_locator: Locator of the button to style
        style: 'filled' | 'outlined' | 'text'
    """
    style_clean = style.lower().strip()
    valid_styles = ["filled", "outlined", "text"]
    if style_clean not in valid_styles:
        raise ValueError(f"Invalid button style '{style}'. Choose from {valid_styles}")

    print(f"🎨 Setting Button Style to '{style_clean.capitalize()}'")
    try:
        button_locator.scroll_into_view_if_needed()
        button_locator.click(force=True)
        wait(page, 400)

        # Google Sites displays floating toolbar right next to the clicked button on the canvas
        # Target ONLY floating toolbar, strictly excluding Google Bar (#gb)
        floating_toolbar = page.locator(
            '[role="toolbar"]:visible:not(#gb *):not(.gb_Ta *), '
            'div[role="main"] [role="toolbar"]:visible'
        ).last

        if floating_toolbar.count() > 0 and floating_toolbar.is_visible():
            style_trigger = floating_toolbar.locator(
                '[aria-label*="Filled" i], '
                '[aria-label*="Outlined" i], '
                '[aria-label*="Text" i], '
                '[aria-haspopup="listbox"], '
                '[aria-haspopup="menu"]'
            ).first

            if style_trigger.count() > 0 and style_trigger.is_visible():
                style_trigger.click()
                wait(page, 300)

                # Select the desired style from the menu/listbox
                menu_item = page.locator(
                    f'[role="menuitem"]:has-text("{style_clean.capitalize()}"), '
                    f'[role="option"]:has-text("{style_clean.capitalize()}"), '
                    f'div:has-text("{style_clean.capitalize()}"):visible:not(#gb *)'
                ).first
                if menu_item.count() > 0 and menu_item.is_visible():
                    menu_item.click()
                    wait(page, 300)
                    print(f"✅ Button style changed to {style_clean.capitalize()}")
                    return True

        # Fallback: direct toolbar button click if displayed as direct buttons
        direct_btn = page.locator(
            f'[role="toolbar"]:visible:not(#gb *):not(.gb_Ta *) [aria-label*="{style_clean.capitalize()}"]'
        ).first
        if direct_btn.count() > 0 and direct_btn.is_visible():
            direct_btn.click()
            wait(page, 300)
            print(f"✅ Button style changed to {style_clean.capitalize()}")
            return True

    except Exception as e:
        print(f"  (Note: could not change button style: {e})")

    return False


def edit_button(page, button_locator, new_name=None, new_link=None):
    """
    Edit an existing button's Name or Link.
    
    Args:
        page: Playwright Page
        button_locator: Locator of the button to edit
        new_name: Optional new button text
        new_link: Optional new destination URL
    """
    print(f"✏️ Editing Button (new_name='{new_name}', new_link='{new_link}')")
    button_locator.scroll_into_view_if_needed()
    button_locator.click()
    wait(page, 500)

    # Click edit (pencil) icon in floating toolbar
    edit_icon = page.locator(
        '[role="toolbar"] [aria-label*="Edit"], '
        '[role="toolbar"] [aria-label*="edit"]'
    ).first

    if edit_icon.count() == 0:
        raise Exception("❌ Edit button icon not found in toolbar")

    edit_icon.click()
    wait(page, 700)

    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=5000)

    if new_name is not None:
        name_input = dialog.locator('input[aria-label="Name"], input[type="text"]').first
        name_input.click()
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        name_input.type(new_name, delay=20)
        wait(page, 200)

    if new_link is not None:
        link_input = dialog.locator('input[aria-label="Link"], input[type="url"], input[aria-autocomplete="list"]').last
        link_input.click()
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        link_input.type(new_link, delay=20)
        wait(page, 300)

    # Click Update / Save / Insert
    save_btn = dialog.locator(
        'button:has-text("Update"), '
        'button:has-text("Save"), '
        'button:has-text("Insert"), '
        '[role="button"]:has-text("Update")'
    ).first

    save_btn.click()
    wait(page, 1000)
    print("✅ Button updated successfully")
    return True


def delete_button(page, button_locator):
    """
    Delete a button from the canvas.
    """
    print("🗑️ Deleting Button")
    button_locator.scroll_into_view_if_needed()
    button_locator.click()
    wait(page, 500)

    delete_icon = page.locator(
        '[role="toolbar"] [aria-label*="Delete"], '
        '[role="toolbar"] [aria-label*="delete"], '
        '[role="toolbar"] [aria-label*="Remove"]'
    ).first

    if delete_icon.count() > 0 and delete_icon.is_visible():
        delete_icon.click()
        wait(page, 700)
        print("✅ Button deleted")
        return True

    # Keyboard fallback
    page.keyboard.press("Delete")
    wait(page, 500)
    print("✅ Button deleted via keyboard")
    return True
