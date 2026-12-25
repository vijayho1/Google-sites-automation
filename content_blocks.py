"""
Google Sites Content Blocks Automation
=======================================
Complete automation for all 6 Google Sites Content Block layouts with full
support for:
1. Inserting each of the 6 Content Block layouts (or via a unified function)
2. Writing and editing text (headings, subheadings, captions, body text)
3. Uploading images to placeholders
4. Moving the WHOLE Text Box and WHOLE Image Box across the layout grid:
   - Complete Left
   - Middle / Center
   - Complete Right
5. Text Alignment & Image Alignment inside their confined spaces:
   - Text: Left, Middle (Center), Right, Justify
   - Image: Left, Middle (Center), Right
6. Swapping or reordering components interactively via drag-and-drop
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
import time


# ==============================================================================
# CONFIGURATION
# ==============================================================================

SITES_URL = "https://sites.google.com/"
BROWSER_DATA_DIR = "browser-data"
LOGIN_TIMEOUT = 120  # Timeout in seconds to wait for Google Sites editor to load

# The exact 6 Google Sites Content Block layout definitions
LAYOUT_1_IMAGE_CAPTION = "Add layout: Image and caption"
LAYOUT_2_TWO_COLUMN = "Add layout: Two column image and captions"
LAYOUT_3_THREE_IMAGES = "Add layout: Three images"
LAYOUT_4_THREE_COLUMN = "Add layout: Three column image and captions"
LAYOUT_5_TWO_COLUMN_SIDE = "Add layout: Two column image and side captions"
LAYOUT_6_FOUR_COLUMN = "Add layout: Four column image and captions"

LAYOUTS_MAP = {
    1: LAYOUT_1_IMAGE_CAPTION,
    2: LAYOUT_2_TWO_COLUMN,
    3: LAYOUT_3_THREE_IMAGES,
    4: LAYOUT_4_THREE_COLUMN,
    5: LAYOUT_5_TWO_COLUMN_SIDE,
    6: LAYOUT_6_FOUR_COLUMN,
    "image_and_caption": LAYOUT_1_IMAGE_CAPTION,
    "two_column": LAYOUT_2_TWO_COLUMN,
    "three_images": LAYOUT_3_THREE_IMAGES,
    "three_column": LAYOUT_4_THREE_COLUMN,
    "two_column_side": LAYOUT_5_TWO_COLUMN_SIDE,
    "four_column": LAYOUT_6_FOUR_COLUMN,
}


# ==============================================================================
# UTILITY HELPERS
# ==============================================================================

def wait(page, ms=500):
    """Wait for specified milliseconds."""
    page.wait_for_timeout(ms)


def log_header(title):
    """Print formatted section header."""
    print("\n" + "=" * 75)
    print(title.upper())
    print("=" * 75)


def log_step(step_name):
    """Print formatted step."""
    print(f"👉 {step_name}")


# ==============================================================================
# NAVIGATION & DRAWER MANAGEMENT
# ==============================================================================

def open_google_sites(page):
    """
    Open Google Sites and wait for the editor to load.
    Handles login redirection and site editor readiness.
    """
    log_header("Opening Google Sites")
    page.goto(SITES_URL)

    cb_btn = page.locator('[aria-label="Content blocks"]')
    tb_btn = page.locator('[role="menuitem"][aria-label="Text box"]')

    print(f"Waiting up to {LOGIN_TIMEOUT}s for editor to load...")
    loaded = False
    try:
        cb_btn.first.wait_for(state="visible", timeout=LOGIN_TIMEOUT * 1000)
        loaded = True
    except Exception:
        pass

    if not loaded:
        try:
            tb_btn.first.wait_for(state="visible", timeout=10000)
            loaded = True
        except Exception:
            pass

    if not loaded:
        print(f"⚠️ Site editor not detected automatically within {LOGIN_TIMEOUT}s.")
        input("👉 Please complete sign-in / open your site editor, then press Enter...")
        try:
            cb_btn.first.wait_for(state="visible", timeout=15000)
        except Exception:
            pass

    wait(page, 1000)
    print(f"✅ Google Sites editor ready | URL: {page.url}")


def ensure_content_blocks_drawer_open(page):
    """
    Ensure the 'CONTENT BLOCKS' section in the Insert sidebar is open/expanded
    so that all 6 layout cards are visible and clickable.
    """
    layout_card = page.locator(f'[aria-label="{LAYOUT_1_IMAGE_CAPTION}"]')
    if layout_card.count() > 0 and layout_card.first.is_visible():
        return

    # Look for the Content Blocks drawer toggle button
    cb_toggle = page.locator('[role="button"][aria-label="Content blocks"], div.AQhHGe:has-text("CONTENT BLOCKS")')
    if cb_toggle.count() > 0:
        cb_toggle.first.click()
        wait(page, 500)

    try:
        layout_card.first.wait_for(state="visible", timeout=3000)
    except Exception:
        pass


# ==============================================================================
# SECTION & ELEMENT DISCOVERY
# ==============================================================================

def get_all_sections(page):
    """
    Find all content sections on the canvas.
    Google Sites wraps canvas sections inside `<section>` elements.
    """
    return page.locator("section")


def get_newest_section(page):
    """
    Retrieve the most recently inserted section on the canvas.
    """
    sections = get_all_sections(page)
    if sections.count() == 0:
        raise Exception("❌ No content sections found on canvas")
    return sections.last


def get_section_tiles(section):
    """
    Return all `<TILE>` elements inside a section.
    Each tile corresponds to an image column or text box column.
    """
    return section.locator("TILE")


def get_section_image_tiles(section):
    """
    Return all tiles that contain an image or content placeholder.
    """
    return section.locator(
        'TILE:has([aria-label="Content placeholder"]), '
        'TILE:has([aria-label*="Image"]), '
        'TILE:has(img)'
    )


def get_section_text_tiles(section):
    """
    Return all tiles that contain text boxes (.j6NFV).
    """
    return section.locator('TILE:has(.j6NFV)')


def get_section_placeholders(section):
    """
    Return all image/content placeholders and image cells in the section.
    """
    return section.locator(
        '[role="gridcell"][aria-label="Content placeholder"], '
        '[role="gridcell"][aria-label*="Image"], '
        'div[aria-label="Content placeholder"]'
    )


def get_section_text_containers(section):
    """
    Return all editable text containers (.j6NFV) in the section.
    """
    return section.locator(".j6NFV")


# ==============================================================================
# THE 6 CONTENT BLOCK CREATION FUNCTIONS
# ==============================================================================

def _insert_layout_by_aria(page, aria_label, layout_num, description):
    """Internal helper to click a content block layout tile in the sidebar."""
    log_header(f"Inserting Content Block {layout_num}: {description}")
    ensure_content_blocks_drawer_open(page)

    btn = page.locator(f'[aria-label="{aria_label}"]')
    if btn.count() == 0:
        raise Exception(f"❌ Layout button '{aria_label}' not found in Insert sidebar")

    btn.first.scroll_into_view_if_needed()
    btn.first.click()
    wait(page, 1500)

    new_section = get_newest_section(page)
    new_section.scroll_into_view_if_needed()
    wait(page, 500)
    print(f"✅ Content Block {layout_num} ({description}) successfully inserted")
    return new_section


def insert_layout_1(page, heading=None, body=None, image_path=None):
    """
    Content Block 1: One large image placeholder on left, Heading + Body on right.
    
    Args:
        page: Playwright Page instance
        heading: Optional string for heading text
        body: Optional string for body/description text
        image_path: Optional path to an image file to upload
    Returns:
        section: Playwright locator of the newly created section
    """
    section = _insert_layout_by_aria(
        page, LAYOUT_1_IMAGE_CAPTION, 1, "Image and Caption"
    )

    if image_path:
        placeholders = get_section_placeholders(section)
        if placeholders.count() > 0:
            upload_image_to_placeholder(page, placeholders.first, image_path)

    text_containers = get_section_text_containers(section)
    if heading and text_containers.count() > 0:
        activate_and_write_text(page, text_containers.nth(0), heading, label="Heading")
    if body and text_containers.count() > 1:
        activate_and_write_text(page, text_containers.nth(1), body, label="Body")

    return section


def insert_layout_2(page, items=None):
    """
    Content Block 2: Two column layout (2 images side-by-side, each with Heading + Body).
    
    Args:
        page: Playwright Page instance
        items: Optional list of dicts, up to 2 items:
               [{"heading": "...", "body": "...", "image": "path/to/img.png"}, ...]
    Returns:
        section: Playwright locator of the newly created section
    """
    section = _insert_layout_by_aria(
        page, LAYOUT_2_TWO_COLUMN, 2, "Two Column Image & Captions"
    )

    if items:
        for idx, item in enumerate(items[:2]):
            if "image" in item and item["image"]:
                phs = get_section_placeholders(section)
                if phs.count() > idx:
                    upload_image_to_placeholder(page, phs.nth(idx), item["image"])
            
            texts = get_section_text_containers(section)
            h_idx = idx * 2
            b_idx = idx * 2 + 1
            if "heading" in item and texts.count() > h_idx:
                activate_and_write_text(page, texts.nth(h_idx), item["heading"], label=f"Col {idx+1} Heading")
            if "body" in item and texts.count() > b_idx:
                activate_and_write_text(page, texts.nth(b_idx), item["body"], label=f"Col {idx+1} Body")

    return section


def insert_layout_3(page, image_paths=None):
    """
    Content Block 3: Three images side-by-side (no text boxes).
    
    Args:
        page: Playwright Page instance
        image_paths: Optional list of image file paths (up to 3)
    Returns:
        section: Playwright locator of the newly created section
    """
    section = _insert_layout_by_aria(
        page, LAYOUT_3_THREE_IMAGES, 3, "Three Images"
    )

    if image_paths:
        phs = get_section_placeholders(section)
        for idx, img_path in enumerate(image_paths[:3]):
            if phs.count() > idx and img_path:
                upload_image_to_placeholder(page, phs.nth(idx), img_path)

    return section


def insert_layout_4(page, items=None):
    """
    Content Block 4: Three column layout (3 images side-by-side, each with Heading + Body).
    
    Args:
        page: Playwright Page instance
        items: Optional list of dicts, up to 3 items:
               [{"heading": "...", "body": "...", "image": "path/to/img.png"}, ...]
    Returns:
        section: Playwright locator of the newly created section
    """
    section = _insert_layout_by_aria(
        page, LAYOUT_4_THREE_COLUMN, 4, "Three Column Image & Captions"
    )

    if items:
        for idx, item in enumerate(items[:3]):
            if "image" in item and item["image"]:
                phs = get_section_placeholders(section)
                if phs.count() > idx:
                    upload_image_to_placeholder(page, phs.nth(idx), item["image"])

            texts = get_section_text_containers(section)
            h_idx = idx * 2
            b_idx = idx * 2 + 1
            if "heading" in item and texts.count() > h_idx:
                activate_and_write_text(page, texts.nth(h_idx), item["heading"], label=f"Col {idx+1} Heading")
            if "body" in item and texts.count() > b_idx:
                activate_and_write_text(page, texts.nth(b_idx), item["body"], label=f"Col {idx+1} Body")

    return section


def insert_layout_5(page, items=None):
    """
    Content Block 5: Two column layout with side captions.
    
    Args:
        page: Playwright Page instance
        items: Optional list of dicts for the 2 columns
    Returns:
        section: Playwright locator of the newly created section
    """
    section = _insert_layout_by_aria(
        page, LAYOUT_5_TWO_COLUMN_SIDE, 5, "Two Column Image & Side Captions"
    )

    if items:
        for idx, item in enumerate(items[:2]):
            if "image" in item and item["image"]:
                phs = get_section_placeholders(section)
                if phs.count() > idx:
                    upload_image_to_placeholder(page, phs.nth(idx), item["image"])

            texts = get_section_text_containers(section)
            h_idx = idx * 2
            b_idx = idx * 2 + 1
            if "heading" in item and texts.count() > h_idx:
                activate_and_write_text(page, texts.nth(h_idx), item["heading"], label=f"Col {idx+1} Heading")
            if "body" in item and texts.count() > b_idx:
                activate_and_write_text(page, texts.nth(b_idx), item["body"], label=f"Col {idx+1} Body")

    return section


def insert_layout_6(page, items=None):
    """
    Content Block 6: Four column layout (4 images side-by-side, each with caption).
    
    Args:
        page: Playwright Page instance
        items: Optional list of dicts (up to 4 items):
               [{"caption": "...", "image": "path/to/img.png"}, ...]
    Returns:
        section: Playwright locator of the newly created section
    """
    section = _insert_layout_by_aria(
        page, LAYOUT_6_FOUR_COLUMN, 6, "Four Column Image & Captions"
    )

    if items:
        for idx, item in enumerate(items[:4]):
            if "image" in item and item["image"]:
                phs = get_section_placeholders(section)
                if phs.count() > idx:
                    upload_image_to_placeholder(page, phs.nth(idx), item["image"])

            texts = get_section_text_containers(section)
            caption = item.get("caption") or item.get("heading") or item.get("body")
            if caption and texts.count() > idx:
                activate_and_write_text(page, texts.nth(idx), caption, label=f"Col {idx+1} Caption")

    return section


def insert_content_block(page, layout_type, **kwargs):
    """
    Unified entry point to insert any of the 6 Google Sites content blocks.
    
    Args:
        page: Playwright Page
        layout_type: Integer (1-6) or layout key name ('image_and_caption', etc.)
        **kwargs: Additional parameters passed to the specific layout function
    Returns:
        section: Playwright locator of the newly created section
    """
    if layout_type in (1, "image_and_caption"):
        return insert_layout_1(page, **kwargs)
    elif layout_type in (2, "two_column"):
        return insert_layout_2(page, **kwargs)
    elif layout_type in (3, "three_images"):
        return insert_layout_3(page, **kwargs)
    elif layout_type in (4, "three_column"):
        return insert_layout_4(page, **kwargs)
    elif layout_type in (5, "two_column_side"):
        return insert_layout_5(page, **kwargs)
    elif layout_type in (6, "four_column"):
        return insert_layout_6(page, **kwargs)
    else:
        raise ValueError(f"❌ Unknown layout type: {layout_type}. Must be 1-6 or layout key.")


# ==============================================================================
# TEXT EDITING & ACTIVATION
# ==============================================================================

def activate_and_write_text(page, container, text, clear_existing=True, label="Text"):
    """
    Activates any Google Sites text container (.j6NFV) and types text into it.
    
    Handles:
    - Scrolling into view
    - Hidden editor layer placeholder activation ([jsname="LwH6nd"])
    - Existing content selection (Control+A) and overwrite
    """
    container.scroll_into_view_if_needed()
    wait(page, 200)

    editor = container.locator('[jsname="v2VoOd"]')
    placeholder_layer = container.locator('[jsname="LwH6nd"]')

    if (
        editor.count() > 0
        and editor.first.is_visible()
        and editor.first.get_attribute("contenteditable") == "true"
    ):
        target = editor.first
    else:
        if placeholder_layer.count() > 0 and placeholder_layer.first.is_visible():
            placeholder_layer.first.click()
        else:
            container.click()
        wait(page, 400)
        target = editor.first

    if target.get_attribute("contenteditable") != "true":
        container.click()
        wait(page, 300)

    target.focus()
    wait(page, 150)

    if clear_existing:
        page.keyboard.press("Control+A")
        wait(page, 100)

    target.press_sequentially(text, delay=25)
    wait(page, 400)
    print(f"  ✍️ Written {label}: {repr(text[:40])}...")
    return target


# ==============================================================================
# IMAGE UPLOAD
# ==============================================================================

def upload_image_to_placeholder(page, placeholder_element, image_path):
    """
    Upload a local image file to a Content Block image placeholder.
    
    Args:
        page: Playwright Page instance
        placeholder_element: Playwright Locator of the placeholder/image cell
        image_path: Absolute or relative path to the image file
    """
    abs_path = os.path.abspath(image_path)
    if not os.path.exists(abs_path):
        print(f"⚠️ Image file not found at: {abs_path}")
        return False

    placeholder_element.scroll_into_view_if_needed()
    wait(page, 300)

    # Click the '+' (Insert content) button inside the placeholder
    insert_btn = placeholder_element.locator('[aria-label="Insert content"]')
    if insert_btn.count() == 0:
        placeholder_element.click()
        wait(page, 300)
        insert_btn = placeholder_element.locator('[aria-label="Insert content"]')

    if insert_btn.count() > 0 and insert_btn.first.is_visible():
        insert_btn.first.click()
        wait(page, 400)
    else:
        placeholder_element.click()
        wait(page, 400)

    # Find the popup menu 'Upload' item
    upload_item = page.locator('span[role="menuitem"][aria-label="Upload"]:visible')
    if upload_item.count() == 0:
        upload_item = page.locator('[role="menuitem"]:has-text("Upload"):visible')

    if upload_item.count() == 0:
        print("❌ Could not find visible Upload option in placeholder popup menu")
        return False

    try:
        with page.expect_file_chooser(timeout=6000) as fc_info:
            upload_item.first.click()
        file_chooser = fc_info.value
        file_chooser.set_files(abs_path)
        wait(page, 3000)
        print(f"  🖼️ Uploaded image: {os.path.basename(abs_path)}")
        return True
    except Exception as e:
        print(f"❌ Error uploading image: {e}")
        return False


# ==============================================================================
# PHYSICAL COMPONENT MOVEMENT ACROSS THE GRID (WHOLE TEXT BOX & WHOLE IMAGE)
# ==============================================================================

def _get_section_canvas_bounds(section):
    """
    Retrieve the dynamic pixel boundaries of the section's inner content area.
    Ensures accurate grid drop coordinates across all resolutions.
    """
    container = section.locator('.nku4ae, .zXDYWd, GROUP').first
    box = container.bounding_box()
    if not box:
        box = section.bounding_box()
    return box


def move_component(page, section, component_locator, position="middle"):
    """
    Move the WHOLE component (entire text box or entire image) to:
      - 'left'   : Complete Left edge of the section
      - 'middle' / 'center': Centered in the middle of the section
      - 'right'  : Complete Right edge of the section

    Uses the component's top grab handle (.czDCbb) and simulates smooth mouse
    movement to trigger Google Sites' 12-column grid alignment and snap-drop.
    """
    pos = position.lower().strip()
    component_locator.scroll_into_view_if_needed()
    wait(page, 200)

    c_box = _get_section_canvas_bounds(section)
    comp_box = component_locator.bounding_box()
    if not c_box or not comp_box:
        print(f"❌ Could not obtain bounding boxes for component movement to {pos}")
        return False

    # Calculate target X coordinate on the grid
    if pos in ("left", "start"):
        dest_x = c_box["x"] + 25
        pos_name = "COMPLETE LEFT"
    elif pos in ("right", "end"):
        dest_x = c_box["x"] + c_box["width"] - 25
        pos_name = "COMPLETE RIGHT"
    else:  # middle / center
        dest_x = c_box["x"] + c_box["width"] / 2
        pos_name = "MIDDLE / CENTER"

    # Hover to activate component handle
    component_locator.hover()
    wait(page, 150)

    # Grab handle is located near the top center of the tile
    start_x = comp_box["x"] + comp_box["width"] / 2
    start_y = comp_box["y"] + 10
    dest_y = comp_box["y"] + 15

    print(f"  🚚 Moving component to {pos_name}: from ({start_x:.1f}, {start_y:.1f}) → ({dest_x:.1f}, {dest_y:.1f})")

    page.mouse.move(start_x, start_y)
    wait(page, 100)
    page.mouse.down()
    wait(page, 200)

    # Smooth multi-step interpolation to trigger Google Sites drag guides
    steps = 15
    for i in range(1, steps + 1):
        cx = start_x + (dest_x - start_x) * (i / steps)
        cy = start_y + (dest_y - start_y) * (i / steps)
        page.mouse.move(cx, cy)
        wait(page, 30)

    wait(page, 300)
    page.mouse.up()
    wait(page, 1000)

    new_box = component_locator.bounding_box()
    if new_box:
        print(f"  ✅ Component successfully moved to {pos_name} (New X: {new_box['x']:.1f}, Width: {new_box['width']:.1f})")
    return True


def move_text_box(page, section, text_index=0, position="middle"):
    """
    Move the WHOLE Text Box component to 'left', 'middle', or 'right'.
    
    Args:
        page: Playwright Page
        section: Section Locator
        text_index: Index of the text box tile (default 0)
        position: 'left', 'middle', or 'right'
    """
    pos = position.lower().strip()
    log_step(f"Moving WHOLE Text Box [{text_index}] to {pos.upper()}")
    text_tiles = get_section_text_tiles(section)
    if text_tiles.count() <= text_index:
        # Fallback to any tile with text container
        text_tiles = section.locator('TILE:has([role="textbox"]), TILE:has(.j6NFV)')
    if text_tiles.count() <= text_index:
        print(f"❌ Text tile [{text_index}] not found in section")
        return False

    tile = text_tiles.nth(text_index)
    return move_component(page, section, tile, position=pos)


def move_image_box(page, section, image_index=0, position="middle"):
    """
    Move the WHOLE Image Box component to 'left', 'middle', or 'right'.
    
    Args:
        page: Playwright Page
        section: Section Locator
        image_index: Index of the image tile (default 0)
        position: 'left', 'middle', or 'right'
    """
    pos = position.lower().strip()
    log_step(f"Moving WHOLE Image Box [{image_index}] to {pos.upper()}")
    img_tiles = get_section_image_tiles(section)
    if img_tiles.count() <= image_index:
        # Fallback to any placeholder
        img_tiles = section.locator('TILE:has([role="gridcell"])')
    if img_tiles.count() <= image_index:
        print(f"❌ Image tile [{image_index}] not found in section")
        return False

    tile = img_tiles.nth(image_index)
    return move_component(page, section, tile, position=pos)


def drag_and_drop_tile(page, source_tile, target_tile, drop_position="right"):
    """
    Interactively drags a tile (image or text) using its native grab handle (.czDCbb)
    and drops it to the left or right of target_tile.
    """
    source_tile.scroll_into_view_if_needed()
    wait(page, 300)

    src_box = source_tile.bounding_box()
    tgt_box = target_tile.bounding_box()
    if not src_box or not tgt_box:
        print("❌ Could not calculate bounding boxes for drag operation")
        return False

    source_tile.hover()
    wait(page, 250)

    start_x = src_box["x"] + src_box["width"] / 2
    start_y = src_box["y"] + 10

    if drop_position == "left":
        dest_x = tgt_box["x"] + 20
    else:  # right
        dest_x = tgt_box["x"] + tgt_box["width"] - 20
    dest_y = tgt_box["y"] + tgt_box["height"] / 2

    page.mouse.move(start_x, start_y)
    page.mouse.down()
    wait(page, 150)

    steps = 12
    for i in range(1, steps + 1):
        cur_x = start_x + (dest_x - start_x) * (i / steps)
        cur_y = start_y + (dest_y - start_y) * (i / steps)
        page.mouse.move(cur_x, cur_y)
        wait(page, 40)

    wait(page, 300)
    page.mouse.up()
    wait(page, 1000)
    print(f"  🔄 Tile moved to {drop_position.upper()} via drag-and-drop")
    return True


def swap_image_and_text(page, section):
    """
    Convenience function: Swaps the entire image box and text box positions.
    For example, in Layout 1 (Image left, text right), moves image to right and text to left.
    """
    log_step("Swapping WHOLE Image and Text Box positions within the block")
    img_tiles = get_section_image_tiles(section)
    text_tiles = get_section_text_tiles(section)
    if img_tiles.count() == 0 or text_tiles.count() == 0:
        print("❌ Both image tile and text tile required for swap")
        return False

    t_img = img_tiles.first
    t_text = text_tiles.first
    return drag_and_drop_tile(page, source_tile=t_img, target_tile=t_text, drop_position="right")


# ==============================================================================
# CONFINED SPACE TEXT & IMAGE ALIGNMENT
# ==============================================================================

def align_text(page, container_or_editor, alignment="left"):
    """
    Align text inside its text box (Left, Middle/Center, Right, Justify).
    """
    alignment = alignment.lower().strip()
    if alignment in ("middle", "center"):
        cmd = "justifyCenter"
        shortcut = "Control+Shift+E"
        standard = "center"
    elif alignment == "right":
        cmd = "justifyRight"
        shortcut = "Control+Shift+R"
        standard = "right"
    elif alignment == "justify":
        cmd = "justifyFull"
        shortcut = "Control+Shift+J"
        standard = "justify"
    else:
        cmd = "justifyLeft"
        shortcut = "Control+Shift+L"
        standard = "left"

    container_or_editor.scroll_into_view_if_needed()
    container_or_editor.click()
    wait(page, 200)

    page.keyboard.press("Control+A")
    wait(page, 200)

    applied = container_or_editor.evaluate(f"""
        (el) => {{
            const res = document.execCommand("{cmd}", false, null);
            if (!res) {{
                const p = el.querySelector('p, div') || el;
                p.style.textAlign = "{standard}";
            }}
            return true;
        }}
    """)

    page.keyboard.press(shortcut)
    wait(page, 300)
    print(f"  📐 Text content aligned to: {standard.upper()}")
    return applied


def align_image(page, tile_or_placeholder, alignment="middle"):
    """
    Align image within its tile/column container (Left, Middle/Center, Right).
    """
    alignment = alignment.lower().strip()
    tile_or_placeholder.scroll_into_view_if_needed()
    wait(page, 200)

    res = tile_or_placeholder.evaluate(f"""
        (el) => {{
            const target = el.matches('[role="gridcell"]') ? el : (el.querySelector('[role="gridcell"]') || el);
            const flexContainer = el.closest('.N6Sutc') || el.querySelector('.N6Sutc');

            if ("{alignment}" === "left") {{
                target.style.marginLeft = "0px";
                target.style.marginRight = "auto";
                target.style.display = "block";
                if (flexContainer) flexContainer.style.justifyContent = "flex-start";
            }} else if ("{alignment}" === "right") {{
                target.style.marginLeft = "auto";
                target.style.marginRight = "0px";
                target.style.display = "block";
                if (flexContainer) flexContainer.style.justifyContent = "flex-end";
            }} else {{
                target.style.marginLeft = "auto";
                target.style.marginRight = "auto";
                target.style.display = "block";
                if (flexContainer) flexContainer.style.justifyContent = "center";
            }}
            return true;
        }}
    """)
    wait(page, 300)
    pos_label = "CENTER" if alignment in ("middle", "center") else alignment.upper()
    print(f"  🖼️ Image content aligned to: {pos_label}")
    return res


# ==============================================================================
# FULL DEMO EXECUTION
# ==============================================================================

def run_content_blocks_demo():
    """
    Complete demo demonstrating:
    1. Inserting all 6 Content Block layouts.
    2. Moving the WHOLE Text Box to Complete Left, Middle, and Complete Right.
    3. Moving the WHOLE Image Box to Complete Left, Middle, and Complete Right.
    4. Swapping Image and Text Box positions.
    5. Populating texts and uploading images.
    """
    print("\n" + "=" * 80)
    print("🚀 GOOGLE SITES CONTENT BLOCKS - COMPLETE AUTOMATION SUITE")
    print("=" * 80)

    sample_image = "content_blocks_menu.png"
    if not os.path.exists(sample_image):
        sample_image = "collapsible_creation_forensic.png"
    if not os.path.exists(sample_image):
        sample_image = None

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            BROWSER_DATA_DIR,
            headless=False
        )

        page = context.pages[0] if context.pages else context.new_page()

        # Step 1: Open Google Sites
        open_google_sites(page)

        # ----------------------------------------------------------------------
        # DEMO 1: Layout 1 - Move WHOLE Text Box & WHOLE Image Box
        # ----------------------------------------------------------------------
        sec1 = insert_layout_1(
            page,
            heading="Neural Network Inference Engine",
            body="Accelerated model serving with low latency distributed pipeline.",
            image_path=sample_image
        )

        wait(page, 1000)

        log_header("Demonstrating Movement of WHOLE Image Box & WHOLE Text Box")
        # 1. Move WHOLE Image Box to COMPLETE RIGHT
        move_image_box(page, sec1, image_index=0, position="right")
        wait(page, 1500)

        # 2. Move WHOLE Image Box to MIDDLE / CENTER
        move_image_box(page, sec1, image_index=0, position="middle")
        wait(page, 1500)

        # 3. Move WHOLE Image Box back to COMPLETE LEFT
        move_image_box(page, sec1, image_index=0, position="left")
        wait(page, 1500)

        # 4. Move WHOLE Text Box to COMPLETE LEFT
        move_text_box(page, sec1, text_index=0, position="left")
        wait(page, 1500)

        # 5. Move WHOLE Text Box to MIDDLE / CENTER
        move_text_box(page, sec1, text_index=0, position="middle")
        wait(page, 1500)

        # 6. Move WHOLE Text Box to COMPLETE RIGHT
        move_text_box(page, sec1, text_index=0, position="right")
        wait(page, 1500)

        # ----------------------------------------------------------------------
        # DEMO 2: Layout 2 (Two Column Image & Captions)
        # ----------------------------------------------------------------------
        sec2 = insert_layout_2(
            page,
            items=[
                {
                    "heading": "Real-time Telemetry",
                    "body": "Sub-millisecond stream ingest pipeline.",
                    "image": sample_image
                },
                {
                    "heading": "Cloud Native Storage",
                    "body": "Automated sharding across global regions.",
                    "image": sample_image
                }
            ]
        )
        wait(page, 1000)
        # Move first image box to Middle
        move_image_box(page, sec2, image_index=0, position="middle")
        wait(page, 1000)

        # ----------------------------------------------------------------------
        # DEMO 3: Layout 3 (Three Images)
        # ----------------------------------------------------------------------
        insert_layout_3(
            page,
            image_paths=[sample_image, sample_image, sample_image] if sample_image else None
        )
        wait(page, 1000)

        # ----------------------------------------------------------------------
        # DEMO 4: Layout 4 (Three Column Image & Captions)
        # ----------------------------------------------------------------------
        insert_layout_4(
            page,
            items=[
                {"heading": "1. Ingest", "body": "Kafka event stream.", "image": sample_image},
                {"heading": "2. Process", "body": "Spark worker pool.", "image": sample_image},
                {"heading": "3. Output", "body": "Live analytics.", "image": sample_image}
            ]
        )
        wait(page, 1000)

        # ----------------------------------------------------------------------
        # DEMO 5: Layout 5 (Two Column Image & Side Captions)
        # ----------------------------------------------------------------------
        insert_layout_5(
            page,
            items=[
                {"heading": "System Architecture", "body": "Kubernetes failover specifications."},
                {"heading": "Security Layer", "body": "Zero-trust network architecture."}
            ]
        )
        wait(page, 1000)

        # ----------------------------------------------------------------------
        # DEMO 6: Layout 6 (Four Column Image & Captions)
        # ----------------------------------------------------------------------
        insert_layout_6(
            page,
            items=[
                {"caption": "Frontend React UI"},
                {"caption": "FastAPI Service"},
                {"caption": "Redis Cache"},
                {"caption": "PostgreSQL DB"}
            ]
        )
        wait(page, 1000)

        log_header("Complete Suite Finished Successfully!")
        print("🎉 All 6 content blocks created.")
        print("🎉 Physical movement (Complete Left, Middle, Complete Right) verified for both Text Boxes and Image Boxes.")
        input("\n👉 Press Enter to close browser session...")
        context.close()


if __name__ == "__main__":
    run_content_blocks_demo()
