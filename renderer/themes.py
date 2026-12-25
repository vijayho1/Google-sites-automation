"""
Google Sites Themes Automation Module
=====================================
Automates site-wide theme styling, color palettes, and typography presets:
1. Selecting Theme:
   - 'Simple'
   - 'Aristotle'
   - 'Diplomat'
   - 'Vision'
   - 'Level'
   - 'Impression'
2. Choosing Theme Color palette or setting Custom Hex accent color
3. Setting Theme Font Style ('Light', 'Classic', 'Heavy')
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import time


def wait(page, ms=500):
    """Small wrapper around wait_for_timeout."""
    page.wait_for_timeout(ms)


def open_themes_tab(page):
    """Switch right-hand sidebar to 'Themes' tab."""
    themes_tab = page.locator('.ZVgrzd [role="tab"]:has-text("Themes"), [role="tab"]:has-text("Themes")').first
    if themes_tab.count() > 0:
        is_selected = themes_tab.get_attribute("aria-selected") == "true"
        if not is_selected:
            themes_tab.click()
            wait(page, 700)
            print("🎨 Switched to Themes tab")


def select_theme(page, theme_name="vision"):
    """
    Apply a global theme to the Google Site.
    
    Args:
        page: Playwright Page
        theme_name: 'simple', 'aristotle', 'diplomat', 'vision', 'level', or 'impression'
    """
    themes_map = {
        "simple": "Simple",
        "aristotle": "Aristotle",
        "diplomat": "Diplomat",
        "vision": "Vision",
        "level": "Level",
        "impression": "Impression"
    }
    clean = theme_name.lower().strip()
    if clean not in themes_map:
        raise ValueError(f"Invalid theme '{theme_name}'. Available: {list(themes_map.keys())}")

    target_name = themes_map[clean]
    print(f"\n🎨 Selecting Global Theme: '{target_name}'")
    open_themes_tab(page)

    # Locate theme card in the themes list
    theme_card = page.locator(
        f'[role="radio"][aria-label*="{target_name}"], '
        f'div[role="button"]:has-text("{target_name}"), '
        f'div:has-text("{target_name}")[role="radio"]'
    ).first

    if not theme_card.is_visible():
        theme_card = page.locator(f'div:has-text("{target_name}")').first

    if theme_card.count() > 0:
        theme_card.scroll_into_view_if_needed()
        theme_card.click()
        wait(page, 1000)
        print(f"✅ Applied theme: '{target_name}'")
        return True

    print(f"⚠️ Theme card '{target_name}' not found")
    return False


def set_theme_color(page, color_index=0, custom_hex=None, color_name=None):
    """
    Select an accent color palette circle or enter a custom hex color.
    
    Args:
        page: Playwright Page
        color_index: Index of the preset color circle (0 to 5)
        custom_hex: Optional hex string (e.g. '#2563EB')
        color_name: Optional name of the color (e.g. 'Blue', 'Magenta', 'Green')
    """
    print(f"\n🎨 Setting Theme Accent Color (index={color_index}, hex={custom_hex}, name={color_name})")
    open_themes_tab(page)

    if custom_hex:
        # Click custom color circle
        custom_btn = page.locator('[role="radio"][aria-label="Custom"]:visible, [aria-label*="Custom color" i]:visible').first
        if custom_btn.count() > 0 and custom_btn.is_visible():
            custom_btn.click()
            wait(page, 400)
            hex_input = page.locator('input[aria-label*="Hex" i], input[type="text"]').last
            if hex_input.count() > 0 and hex_input.is_visible():
                hex_input.click()
                hex_input.fill(custom_hex.replace("#", ""))
                page.keyboard.press("Enter")
                wait(page, 400)
                print(f"✅ Custom hex color '{custom_hex}' applied")
                return True

    if color_name:
        named_radio = page.locator(f'[role="radio"][aria-label*="{color_name}" i]:visible').first
        if named_radio.count() > 0 and named_radio.is_visible():
            named_radio.click()
            wait(page, 400)
            print(f"✅ Accent color '{color_name}' applied")
            return True

    # Otherwise click preset circle by index among visible color radios
    visible_radios = [r for r in page.locator('[role="radio"]').all() if r.is_visible()]
    if len(visible_radios) > color_index:
        target_radio = visible_radios[color_index]
        label = target_radio.get_attribute("aria-label") or f"index {color_index}"
        target_radio.click()
        wait(page, 400)
        print(f"✅ Theme color '{label}' (index {color_index}) applied")
        return True

    print("⚠️ Could not locate color palette circles")
    return False


def set_theme_font_style(page, font_style="classic"):
    """
    Set the theme typography preset style: 'light', 'classic', or 'heavy'.
    """
    valid = ["light", "classic", "heavy"]
    clean = font_style.lower().strip()
    if clean not in valid:
        raise ValueError(f"Invalid font style '{font_style}'. Choose from {valid}")

    print(f"\n🔤 Setting Theme Font Style: '{clean.capitalize()}'")
    open_themes_tab(page)

    font_dropdown = page.locator('[aria-label*="Font style"], [aria-haspopup="listbox"]:has-text("Font style")').first
    if font_dropdown.count() > 0 and font_dropdown.is_visible():
        font_dropdown.click()
        wait(page, 400)
        opt = page.locator(f'[role="option"]:has-text("{clean.capitalize()}")').first
        if opt.count() > 0 and opt.is_visible():
            opt.click()
            wait(page, 500)
            print(f"✅ Theme font style changed to '{clean.capitalize()}'")
            return True

    print(f"⚠️ Could not set theme font style to '{clean.capitalize()}'")
    return False
