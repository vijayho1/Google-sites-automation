"""
Google Sites Text Automation & Typography Styling Module
========================================================
Comprehensive text insertion and rich-text styling engine:
1. Inserting regular text boxes
2. Selecting full text or character ranges (DOM TreeWalker)
3. Formatting phrases / substrings
4. Styling:
   - Bold, Italic, Underline
   - Font Family (Roboto, Montserrat, Lexend, Arial, etc.)
   - Font Size (e.g. 12, 14, 18, 24, 30, 36)
   - Font Colors (e.g. blue, green, red, custom hex)
   - Alignment (Left, Center, Right, Justify)
"""

from playwright.sync_api import sync_playwright
import time


def wait(page, ms=500):
    page.wait_for_timeout(ms)


def open_insert_tab(page):
    insert_tab = page.locator('.ZVgrzd [role="tab"]:has-text("Insert"), [role="tab"]:has-text("Insert")').first
    if insert_tab.count() > 0 and insert_tab.is_visible():
        if insert_tab.get_attribute("aria-selected") != "true":
            insert_tab.click()
            wait(page, 500)


def get_editor(page):
    """Find the most recent visible Google Sites text editor container."""
    container = page.locator(
        'div[role="main"] div[role="textbox"]:visible, '
        'div[role="main"] .j6NFV:visible, '
        'div[role="textbox"]:visible, '
        '.j6NFV:visible'
    ).last
    if container.count() > 0:
        return container
    return page.locator('div[role="textbox"], .j6NFV').last


def select_all(editor):
    """Select all text inside the editor."""
    editor.click(force=True)
    page = editor.page
    page.keyboard.press("Control+A")
    wait(page, 150)


def select_text(editor, start, end):
    """
    Select characters from `start` to `end`.
    Uses DOM TreeWalker to reliably handle split formatting nodes.
    """
    page = editor.page
    editor.evaluate(
        """
        (el, positions) => {
            el.focus();
            let [start, end] = positions;
            const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
            const nodes = [];
            let node;
            let globalOffset = 0;

            while (node = walker.nextNode()) {
                const length = node.textContent.length;
                nodes.push({ node, start: globalOffset, end: globalOffset + length });
                globalOffset += length;
            }

            if (end > globalOffset) end = globalOffset;
            if (start < 0 || start >= end) {
                return false;
            }

            let startNode = null, startOffset = 0;
            for (const item of nodes) {
                if (start >= item.start && start <= item.end) {
                    startNode = item.node;
                    startOffset = start - item.start;
                    break;
                }
            }

            let endNode = null, endOffset = 0;
            for (const item of nodes) {
                if (end >= item.start && end <= item.end) {
                    endNode = item.node;
                    endOffset = end - item.start;
                    break;
                }
            }

            if (!startNode || !endNode) {
                return false;
            }

            const range = document.createRange();
            range.setStart(startNode, startOffset);
            range.setEnd(endNode, endOffset);

            const selection = window.getSelection();
            selection.removeAllRanges();
            selection.addRange(range);
            return true;
        }
        """,
        [start, end]
    )
    page.wait_for_timeout(150)


def apply_bold(page):
    page.keyboard.press("Control+B")
    wait(page, 150)


def apply_italic(page):
    page.keyboard.press("Control+I")
    wait(page, 150)


def apply_underline(page):
    page.keyboard.press("Control+U")
    wait(page, 150)


def apply_font(page, editor, font_name):
    """Apply font family by clicking font dropdown."""
    try:
        font_dropdown = page.locator(
            '[data-tooltip*="Font" i], '
            '[aria-label*="font family" i], '
            '[aria-label="Font"], '
            '[aria-haspopup="listbox"]:visible'
        ).first
        if font_dropdown.count() > 0 and font_dropdown.is_visible():
            font_dropdown.click()
            wait(page, 300)
            item = page.locator(f'[role="menuitem"]:has-text("{font_name}"), [role="option"]:has-text("{font_name}")').first
            if item.count() > 0 and item.is_visible():
                item.click()
                wait(page, 200)
                return True
    except Exception as e:
        print(f"  (Note: could not apply font {font_name}: {e})")
    return False


def apply_font_size(page, editor, size):
    """Apply font size to selected text."""
    try:
        size_input = page.locator('input[aria-label*="Font size" i]').first
        if size_input.count() > 0 and size_input.is_visible():
            size_input.click()
            page.keyboard.press("Control+A")
            size_input.fill(str(size))
            page.keyboard.press("Enter")
            wait(page, 200)
            return True
    except Exception as e:
        print(f"  (Note: could not apply font size {size}: {e})")
    return False


def apply_color(page, editor, color_name):
    """Apply text color from palette."""
    try:
        color_btn = page.locator('[aria-label*="Text color" i], [aria-label*="color" i]').first
        if color_btn.count() > 0 and color_btn.is_visible():
            color_btn.click()
            wait(page, 300)
            swatch = page.locator(f'[aria-label*="{color_name}" i], div[title*="{color_name}" i]').first
            if swatch.count() > 0 and swatch.is_visible():
                swatch.click()
                wait(page, 200)
                return True
            page.keyboard.press("Escape")
    except Exception as e:
        print(f"  (Note: could not apply color {color_name}: {e})")
    return False


def format_phrase(page, editor, full_text, phrase, bold=False, italic=False, underline=False, font=None, size=None, color=None):
    """Search for phrase within full_text and apply formatting to its range."""
    start = full_text.find(phrase)
    if start == -1:
        print(f"  ⚠️ Phrase '{phrase}' not found in text, skipping formatting")
        return False
    end = start + len(phrase)

    try:
        select_text(editor, start, end)
        if bold:
            apply_bold(page)
        if italic:
            apply_italic(page)
        if underline:
            apply_underline(page)
        if font:
            apply_font(page, editor, font)
        if size:
            apply_font_size(page, editor, size)
        if color:
            apply_color(page, editor, color)
        return True
    except Exception as e:
        print(f"  ⚠️ Formatting error on phrase '{phrase}': {e}")
        return False


def type_text(page, text, delay=12):
    """
    Simulate realistic typing to ensure Google Sites' internal rich-text model
    captures keystrokes, updates document state, and auto-saves to Google Drive.
    """
    if not text:
        return
    # For large text blocks, keep delay brisk (e.g. 10ms) to stay responsive while generating events
    char_delay = delay if len(text) < 80 else max(6, min(delay, 10))
    page.keyboard.type(text, delay=char_delay)

    # Force change-tracking event listener to acknowledge dirty state
    page.keyboard.press("Space")
    page.wait_for_timeout(40)
    page.keyboard.press("Backspace")
    page.wait_for_timeout(300)


def insert_text(page, text):
    """Insert a standard text box and realistically type text into it so it persists to Drive."""
    open_insert_tab(page)
    text_box_btn = page.locator('[role="menuitem"][aria-label="Text box"], [aria-label="Text box"]').first
    text_box_btn.scroll_into_view_if_needed()
    text_box_btn.click()
    wait(page, 600)

    try:
        editor = get_editor(page)
        editor.click(force=True)
        wait(page, 200)
    except Exception:
        pass

    type_text(page, text)
    wait(page, 400)
    return get_editor(page)


def insert_text_in_empty_space(page, target_tile, text, position="right"):
    """
    Inserts a new text box and moves it into the empty space adjacent to target_tile
    (e.g., beside an image or embed widget) using Google Sites' 12-column grid.
    """
    print(f"\n📝 Adding Text Box in empty space ({position.upper()})")
    
    # 1. Insert new text box
    editor = insert_text(page, text)
    new_tile = page.locator('TILE:has(.j6NFV):visible, div[role="gridcell"]:has(.j6NFV):visible').last
    
    # 2. Drag into empty space adjacent to target_tile
    try:
        new_tile.scroll_into_view_if_needed()
        src_box = new_tile.bounding_box()
        tgt_box = target_tile.bounding_box()
        
        if src_box and tgt_box:
            # Hover to activate drag handle
            new_tile.hover()
            wait(page, 200)
            
            start_x = src_box["x"] + src_box["width"] / 2
            start_y = src_box["y"] + 8
            
            if position.lower() == "left":
                dest_x = tgt_box["x"] + 25
            else:  # right
                dest_x = tgt_box["x"] + tgt_box["width"] + 40
            dest_y = tgt_box["y"] + tgt_box["height"] / 2
            
            page.mouse.move(start_x, start_y)
            page.mouse.down()
            wait(page, 150)
            
            steps = 15
            for i in range(1, steps + 1):
                cur_x = start_x + (dest_x - start_x) * (i / steps)
                cur_y = start_y + (dest_y - start_y) * (i / steps)
                page.mouse.move(cur_x, cur_y)
                wait(page, 30)
            
            wait(page, 200)
            page.mouse.up()
            wait(page, 800)
            print(f"✅ Text Box successfully moved into empty space on the {position.upper()}")
            return editor
    except Exception as e:
        print(f"  (Notice moving text box to empty space: {e})")
        
    return editor


def insert_side_by_side_text(page, left_text, right_text, heading_left=None, heading_right=None):
    """
    Creates a clean side-by-side 2-column text layout utilizing empty horizontal space.
    Uses Google Sites Content Block 2 (Two column layout) with text boxes.
    """
    print("\n📰 Inserting Side-by-Side Two-Column Text Block")
    open_insert_tab(page)
    
    # Use Content Block 2 (Two column layout)
    layout_btn = page.locator('[aria-label*="Two column" i], [aria-label*="2 column" i]').first
    if layout_btn.count() > 0 and layout_btn.is_visible():
        layout_btn.scroll_into_view_if_needed()
        layout_btn.click()
        wait(page, 1000)
        
        # Get editors in the newly created section
        sec = page.locator('div[role="main"] section:last-of-type')
        text_boxes = sec.locator('.j6NFV:visible, div[role="textbox"]:visible')
        
        if text_boxes.count() >= 2:
            # Column 1
            text_boxes.nth(0).click(force=True)
            if heading_left:
                type_text(page, heading_left)
                page.keyboard.press("Enter")
            type_text(page, left_text)
            wait(page, 300)
            
            # Column 2
            text_boxes.nth(1).click(force=True)
            if heading_right:
                type_text(page, heading_right)
                page.keyboard.press("Enter")
            type_text(page, right_text)
            wait(page, 400)
            print("✅ Side-by-side text block populated successfully")
            return sec
            
    # Fallback to standard text box with empty space drag
    t1 = insert_text(page, left_text)
    t2 = insert_text_in_empty_space(page, t1, right_text, position="right")
    return t2
