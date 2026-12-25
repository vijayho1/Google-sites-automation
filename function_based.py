from playwright.sync_api import sync_playwright


# ============================================================
# CONFIG
# ============================================================

SITE_URL = "https://sites.google.com/"
LOGIN_TIMEOUT = 120  # Time limit in seconds to wait for login and editor loading

# Project Showcase Content
HERO_TITLE = "PROJECT NEXUS: Autonomous Distributed AI Engine"
HIGHLIGHTS_TEXT = "Key Highlights: Real-Time Stream Analytics & Sub-Millisecond Event Pipeline"
COLLAPSIBLE_HEADING = "System Architecture & Infrastructure Specifications"
COLLAPSIBLE_BODY = "Core Pipeline: Kubernetes cluster with automated failover, distributed cache, and telemetry."


# ============================================================
# BASIC HELPERS
# ============================================================

def get_editor(page):
    """
    Find the active Google Sites contenteditable text editor.
    """
    editor = page.locator('[contenteditable="true"][role="textbox"]')
    if editor.count() == 0:
        raise Exception("❌ Editor not found")
    return editor.last


def select_all(editor):
    """
    Select all text inside the editor.
    """
    editor.click()
    page = editor.page
    page.keyboard.press("Control+A")
    page.wait_for_timeout(200)


# ============================================================
# SMART TEXT SELECTION
# ============================================================

def select_text(editor, start, end):
    """
    Select characters from `start` to `end`.

    Works reliably even after Google Sites splits the text into
    multiple DOM text nodes/spans because of formatting.
    """
    editor.evaluate(
        """
        (el, positions) => {
            let [start, end] = positions;
            const walker = document.createTreeWalker(
                el,
                NodeFilter.SHOW_TEXT
            );

            const nodes = [];
            let node;
            let globalOffset = 0;

            while (node = walker.nextNode()) {
                const length = node.textContent.length;
                nodes.push({
                    node: node,
                    start: globalOffset,
                    end: globalOffset + length
                });
                globalOffset += length;
            }

            if (end > globalOffset) {
                end = globalOffset;
            }

            if (start < 0 || start >= end) {
                throw new Error(
                    `Invalid selection ${start}:${end}. Total text length: ${globalOffset}`
                );
            }

            let startNode = null;
            let startOffset = 0;
            for (const item of nodes) {
                if (start >= item.start && start <= item.end) {
                    startNode = item.node;
                    startOffset = start - item.start;
                    break;
                }
            }

            let endNode = null;
            let endOffset = 0;
            for (const item of nodes) {
                if (end >= item.start && end <= item.end) {
                    endNode = item.node;
                    endOffset = end - item.start;
                    break;
                }
            }

            if (!startNode || !endNode) {
                throw new Error(`Could not map selection ${start}:${end}`);
            }

            const range = document.createRange();
            range.setStart(startNode, startOffset);
            range.setEnd(endNode, endOffset);

            const selection = window.getSelection();
            selection.removeAllRanges();
            selection.addRange(range);
        }
        """,
        [start, end]
    )

    editor.page.wait_for_timeout(200)
    print(f"  ✅ Selected characters {start} → {end}")


def debug_selection(editor):
    """
    Print the currently selected text.
    """
    result = editor.evaluate(
        """
        () => {
            const selection = window.getSelection();
            return {
                text: selection.toString(),
                rangeCount: selection.rangeCount
            };
        }
        """
    )
    print("  Selection:", result)


# ============================================================
# BOLD
# ============================================================

def apply_bold(page):
    """
    Apply bold to current selection.
    """
    bold = page.get_by_role("button", name="Bold")
    if bold.count() == 0:
        print("❌ Bold button not found")
        return False

    bold.first.click()
    page.wait_for_timeout(300)
    print("  ✅ Bold applied")
    return True


# ============================================================
# ITALIC
# ============================================================

def apply_italic(page):
    """
    Apply italic to current selection.
    """
    italic = page.get_by_role("button", name="Italic")
    if italic.count() == 0:
        print("❌ Italic button not found")
        return False

    italic.first.click()
    page.wait_for_timeout(300)
    print("  ✅ Italic applied")
    return True


# ============================================================
# UNDERLINE
# ============================================================

def apply_underline(page):
    """
    Apply underline to current selection.
    """
    underline = page.get_by_role("button", name="Underline")
    if underline.count() == 0:
        print("❌ Underline button not found")
        return False

    underline.first.click()
    page.wait_for_timeout(300)
    print("  ✅ Underline applied")
    return True


# ============================================================
# FONT
# ============================================================

def apply_font(page, editor, font_name):
    """
    Apply a Google Sites font to the current selection.
    """
    print(f"  Selecting font: {font_name}")

    # Find font menu button (handles any active font name)
    font_button = page.locator(
        '[data-tooltip*="Font"], [aria-label="Font family"], [aria-label="Font"], '
        '[aria-label="Lato"], [aria-label="Arial"], [aria-label="Montserrat"], '
        '[aria-label="Lexend"], [aria-label="Roboto"]'
    )

    if font_button.count() == 0:
        print("❌ Font button not found")
        return False

    clicked = False
    for i in range(font_button.count()):
        try:
            if font_button.nth(i).is_visible():
                font_button.nth(i).click()
                clicked = True
                break
        except Exception:
            pass

    if not clicked:
        print("❌ Could not open font menu")
        return False

    page.wait_for_timeout(700)

    action_id = f'docs-font-family-polymorphic-{font_name}--Menu'
    font_action = page.locator(f'[data-action-id="{action_id}"]')

    if font_action.count() == 0:
        # Fallback to menu items containing the font name
        menu_items = page.locator('[role="menuitem"], [role="option"]')
        matched = None
        for i in range(menu_items.count()):
            try:
                item = menu_items.nth(i)
                if font_name.lower() in (item.inner_text() or "").lower():
                    matched = item
                    break
            except Exception:
                pass
        if matched is not None:
            font_action = matched
        else:
            print(f"❌ Font action not found: {font_name}")
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)
            return False

    element = font_action.first
    element.evaluate(
        """
        (el) => {
            const rect = el.getBoundingClientRect();
            const x = rect.left + rect.width / 2;
            const y = rect.top + rect.height / 2;
            const events = ["mousedown", "mouseup", "click"];
            for (const type of events) {
                el.dispatchEvent(
                    new MouseEvent(type, {
                        bubbles: true,
                        cancelable: true,
                        view: window,
                        clientX: x,
                        clientY: y
                    })
                );
            }
        }
        """
    )

    page.wait_for_timeout(800)
    html = editor.evaluate("(el) => el.outerHTML")

    if f"docs-{font_name}" in html:
        print(f"  ✅ Font applied: {font_name}")
        return True

    print(f"  ⚠️ Font menu clicked: {font_name}")
    return False


# ============================================================
# FONT SIZE
# ============================================================

def apply_font_size(page, editor, size):
    """
    Apply font size to the current selection.
    """
    print(f"  Selecting font size: {size}")

    controls = page.locator('[role="combobox"]')
    visible_control = None

    for i in range(controls.count()):
        try:
            control = controls.nth(i)
            if control.is_visible() and control.get_attribute("aria-label") == "Font size":
                visible_control = control
                break
        except Exception:
            pass

    if visible_control is None:
        print("❌ Font size control not found")
        return False

    visible_control.click()
    page.wait_for_timeout(500)

    size_text = page.get_by_text(str(size), exact=True)
    visible_size = None

    for i in range(size_text.count()):
        try:
            if size_text.nth(i).is_visible():
                visible_size = size_text.nth(i)
                break
        except Exception:
            pass

    if visible_size is None:
        print(f"❌ Font size {size} not found")
        return False

    visible_size.click()
    page.wait_for_timeout(700)
    print(f"  ✅ Font size applied: {size}px")
    return True


# ============================================================
# TEXT COLOR
# ============================================================

def apply_color(page, editor, color_name):
    """
    Apply a named Google Sites text color.
    """
    print(f"  Selecting color: {color_name}")

    text_color = page.locator('[aria-label="Text color"]')
    if text_color.count() == 0:
        print("❌ Text color button not found")
        return False

    clicked = False
    for i in range(text_color.count()):
        try:
            if text_color.nth(i).is_visible():
                text_color.nth(i).click()
                clicked = True
                break
        except Exception:
            pass

    if not clicked:
        print("❌ Could not open color menu")
        return False

    page.wait_for_timeout(700)

    color = page.get_by_label(color_name, exact=True)
    if color.count() == 0:
        color = page.get_by_text(color_name, exact=True)

    visible_color = None
    for i in range(color.count()):
        try:
            if color.nth(i).is_visible():
                visible_color = color.nth(i)
                break
        except Exception:
            pass

    if visible_color is None:
        print(f"❌ Color not found: {color_name}")
        return False

    visible_color.click()
    page.wait_for_timeout(700)
    print(f"  ✅ Color applied: {color_name}")
    return True


# ============================================================
# FORMAT SELECTION & PHRASE
# ============================================================

def format_selection(
    page,
    editor,
    start,
    end,
    bold=False,
    italic=False,
    underline=False,
    font=None,
    size=None,
    color=None
):
    """
    Format a specific character range within an editor.
    """
    print(f"\n--- FORMATTING [{start}:{end}] ---")

    if bold:
        select_text(editor, start, end)
        apply_bold(page)

    if italic:
        select_text(editor, start, end)
        apply_italic(page)

    if underline:
        select_text(editor, start, end)
        apply_underline(page)

    if font:
        select_text(editor, start, end)
        apply_font(page, editor, font)

    if size:
        select_text(editor, start, end)
        apply_font_size(page, editor, size)

    if color:
        select_text(editor, start, end)
        apply_color(page, editor, color)

    print(f"  ✅ Finished formatting [{start}:{end}]")


def format_phrase(
    page,
    editor,
    full_text,
    phrase,
    bold=False,
    italic=False,
    underline=False,
    font=None,
    size=None,
    color=None
):
    """
    Format a specific substring/phrase within full_text inside editor.
    Automatically computes exact start and end offsets.
    """
    if phrase not in full_text:
        raise ValueError(f"Phrase '{phrase}' not found in '{full_text}'")

    start = full_text.index(phrase)
    end = start + len(phrase)
    print(f"\nFormatting phrase: {repr(phrase)} (indices {start}:{end})")
    format_selection(
        page,
        editor,
        start,
        end,
        bold=bold,
        italic=italic,
        underline=underline,
        font=font,
        size=size,
        color=color
    )


# ============================================================
# INSERT NORMAL TEXT BOX
# ============================================================

def insert_text(page, text):
    """
    Create a Google Sites text box and insert text.
    """
    text_box = page.locator('[role="menuitem"][aria-label="Text box"]')
    try:
        text_box.first.wait_for(state="visible", timeout=10000)
    except Exception:
        pass

    if text_box.count() == 0:
        raise Exception("❌ Text box button not found")

    text_box.first.click()
    page.wait_for_timeout(1000)

    editors = page.locator('[contenteditable="true"][role="textbox"]')
    editor = editors.last

    editor.click()
    page.wait_for_timeout(200)

    editor.press_sequentially(text, delay=25)
    page.wait_for_timeout(500)
    print(f"✅ Text inserted: {repr(text[:45])}...")

    editor_id = editor.get_attribute("id")
    if editor_id:
        return page.locator(f'#{editor_id}')
    return editor


# ============================================================
# COLLAPSIBLE GROUP SUPPORT
# ============================================================

def open_content_blocks(page):
    """
    Open the Content blocks panel if not already open.
    """
    cb = page.locator('[aria-label="Content blocks"]')
    if cb.count() > 0 and cb.first.is_visible():
        cb.first.click()
        page.wait_for_timeout(600)


def insert_collapsible_group(page):
    """
    Insert a collapsible group block into Google Sites.
    """
    open_content_blocks(page)

    block = page.locator('[role="menuitem"][aria-label="Collapsible group"]')
    if block.count() == 0:
        raise Exception("❌ Collapsible group option not found")

    block.first.click()
    page.wait_for_timeout(1500)
    print("✅ Collapsible group inserted")


def get_all_collapsible_groups(page):
    """
    Find all actual collapsible groups on the page (groups with 2 j6NFV containers).
    """
    all_groups = page.locator('GROUP.hJDwNd-AhqUyc-uQSCkd')
    collapsible = []
    for i in range(all_groups.count()):
        g = all_groups.nth(i)
        if g.locator("div.j6NFV").count() >= 2:
            collapsible.append(g)
    return collapsible


def get_newest_collapsible_group(page):
    """
    Get the most recently inserted collapsible group.
    """
    groups = get_all_collapsible_groups(page)
    if not groups:
        raise Exception("❌ No collapsible group found on page")
    return groups[-1]


def activate_and_write_collapsible_editor(page, container, text, name):
    """
    Activates a collapsible editor container (heading or body) and types text.
    Returns the active contenteditable editor.
    """
    container.scroll_into_view_if_needed()
    page.wait_for_timeout(200)

    editor = container.locator('[jsname="v2VoOd"]')
    layer = container.locator('[jsname="LwH6nd"]')

    if (
        editor.count() > 0
        and editor.first.is_visible()
        and editor.first.get_attribute("contenteditable") == "true"
    ):
        target = editor.first
    else:
        if layer.count() > 0 and layer.first.is_visible():
            layer.first.click()
        else:
            container.click()
        page.wait_for_timeout(400)
        target = editor.first

    if target.get_attribute("contenteditable") != "true":
        container.click()
        page.wait_for_timeout(400)

    target.focus()
    page.wait_for_timeout(200)

    page.keyboard.press("Control+A")
    page.wait_for_timeout(100)

    target.press_sequentially(text, delay=25)
    page.wait_for_timeout(400)
    print(f"  ✅ {name} written: {repr(target.inner_text())}")

    target_id = target.get_attribute("id")
    if target_id:
        return page.locator(f'#{target_id}')
    return target


def write_collapsible_group(page, heading_text, body_text):
    """
    Writes into both heading and body of the newest collapsible box.
    Returns (heading_editor, body_editor) for further formatting.
    """
    group = get_newest_collapsible_group(page)
    containers = group.locator("div.j6NFV")
    if containers.count() < 2:
        raise Exception("❌ Collapsible group has fewer than 2 containers")

    heading_container = containers.nth(0)
    body_container = containers.nth(1)

    # 1. Heading
    print("\nWriting collapsible heading...")
    heading_editor = activate_and_write_collapsible_editor(
        page, heading_container, heading_text, "Collapsible Heading"
    )

    page.wait_for_timeout(500)

    # 2. Expand body if collapsed
    if not body_container.is_visible():
        heading_container.click()
        page.wait_for_timeout(400)

    # 3. Body
    print("Writing collapsible body (collapsed section)...")
    body_editor = activate_and_write_collapsible_editor(
        page, body_container, body_text, "Collapsible Body"
    )

    return heading_editor, body_editor


# ============================================================
# DIVIDER BLOCK SUPPORT
# ============================================================

def insert_divider(page):
    """
    Insert a divider block into Google Sites.
    Locates the 'Divider' option in the Insert panel / Content blocks,
    scrolls it into view, and clicks it to place a horizontal divider line.
    """
    divider = page.locator('[role="menuitem"][aria-label="Divider"]')
    if divider.count() == 0 or not divider.first.is_visible():
        open_content_blocks(page)

    if divider.count() == 0:
        divider = page.get_by_role("menuitem", name="Divider")
    if divider.count() == 0:
        divider = page.locator('[aria-label="Divider"], [data-tooltip="Divider"]')

    if divider.count() == 0:
        raise Exception("❌ Divider option not found in Insert panel")

    divider.first.scroll_into_view_if_needed()
    divider.first.click()
    page.wait_for_timeout(1000)
    print("✅ Divider block inserted")


def get_all_dividers(page):
    """
    Find all divider elements/sections on the page.
    """
    dividers = page.locator('hr, [role="separator"]')
    if dividers.count() == 0:
        dividers = page.locator('GROUP.hJDwNd-AhqUyc-uQSCkd:has(hr)')
    return dividers


def get_newest_divider(page):
    """
    Get the most recently inserted divider element on the page.
    """
    dividers = get_all_dividers(page)
    if dividers.count() == 0:
        return None
    return dividers.last


# ============================================================
# DEBUG HTML
# ============================================================

def print_editor_html(editor, label="EDITOR HTML"):
    """
    Print current editor HTML safely.
    """
    print()
    print("=" * 60)
    print(label)
    print("=" * 60)
    try:
        print(editor.evaluate("(el) => el.outerHTML"))
    except Exception as e:
        print(f"  (Could not retrieve HTML: {e})")


# ============================================================
# MAIN
# ============================================================

with sync_playwright() as p:

    # --------------------------------------------------------
    # Persistent browser
    # --------------------------------------------------------

    context = p.chromium.launch_persistent_context(
        "browser-data",
        headless=False
    )

    page = context.pages[0] if context.pages else context.new_page()

    # --------------------------------------------------------
    # Open Google Sites & smart wait for login / editor
    # --------------------------------------------------------

    page.goto(SITE_URL)

    text_box = page.locator('[role="menuitem"][aria-label="Text box"]')

    print(f"\n⏳ Waiting up to {LOGIN_TIMEOUT}s for Google Sites editor to load...")
    print("👉 If prompted to log in, please complete sign-in in the opened browser window.")
    print("👉 If you are on the Sites dashboard, please click and open your site editor.\n")

    try:
        text_box.first.wait_for(state="visible", timeout=LOGIN_TIMEOUT * 1000)
        page.wait_for_timeout(1000)
        print("✅ Google Sites editor loaded successfully!")
    except Exception:
        if text_box.count() == 0:
            print(f"\n⚠️ Editor not detected within {LOGIN_TIMEOUT} seconds.")
            input("👉 Please complete login / open your site editor in the browser, then press Enter to continue...")
            try:
                text_box.first.wait_for(state="visible", timeout=15000)
            except Exception:
                pass

    print("URL:", page.url)
    print("TITLE:", page.title())

    # ========================================================
    # SECTION 1: HERO / PROJECT HEADLINE TEXT BOX
    # ========================================================
    print("\n" + "=" * 70)
    print("SECTION 1: INSERTING & STYLING PROJECT HERO TITLE")
    print("=" * 70)

    hero_editor = insert_text(page, HERO_TITLE)

    # Style: "PROJECT NEXUS:" -> Bold + Montserrat + Blue accent
    format_phrase(
        page,
        hero_editor,
        HERO_TITLE,
        "PROJECT NEXUS:",
        bold=True,
        font="Montserrat",
        color="blue"
    )

    # Style: "Autonomous" -> Italic + Lexend
    format_phrase(
        page,
        hero_editor,
        HERO_TITLE,
        "Autonomous",
        italic=True,
        font="Lexend"
    )

    # Style: "Distributed AI Engine" -> Bold + Roboto
    format_phrase(
        page,
        hero_editor,
        HERO_TITLE,
        "Distributed AI Engine",
        bold=True,
        font="Roboto"
    )

    # ========================================================
    # SECTION 2: KEY HIGHLIGHTS TEXT BOX
    # ========================================================
    print("\n" + "=" * 70)
    print("SECTION 2: INSERTING & STYLING KEY HIGHLIGHTS")
    print("=" * 70)

    highlights_editor = insert_text(page, HIGHLIGHTS_TEXT)

    # Style: "Key Highlights:" -> Bold + Underline + Roboto + Blue
    format_phrase(
        page,
        highlights_editor,
        HIGHLIGHTS_TEXT,
        "Key Highlights:",
        bold=True,
        underline=True,
        font="Roboto",
        color="blue"
    )

    # Style: "Real-Time Stream Analytics" -> Bold + Green accent
    format_phrase(
        page,
        highlights_editor,
        HIGHLIGHTS_TEXT,
        "Real-Time Stream Analytics",
        bold=True,
        color="green"
    )

    # Style: "Sub-Millisecond Event Pipeline" -> Italic + Underline + Montserrat
    format_phrase(
        page,
        highlights_editor,
        HIGHLIGHTS_TEXT,
        "Sub-Millisecond Event Pipeline",
        italic=True,
        underline=True,
        font="Montserrat"
    )

    # ========================================================
    # SECTION 3: COLLAPSIBLE TECHNICAL ARCHITECTURE BOX
    # ========================================================
    print("\n" + "=" * 70)
    print("SECTION 3: INSERTING & STYLING COLLAPSIBLE SPECIFICATIONS")
    print("=" * 70)

    insert_collapsible_group(page)

    col_heading_editor, col_body_editor = write_collapsible_group(
        page,
        heading_text=COLLAPSIBLE_HEADING,
        body_text=COLLAPSIBLE_BODY
    )

    # Style inside Collapsible Heading: "System Architecture" -> Bold + Lexend + Blue
    format_phrase(
        page,
        col_heading_editor,
        COLLAPSIBLE_HEADING,
        "System Architecture",
        bold=True,
        font="Lexend",
        color="blue"
    )

    # Style inside Collapsible Heading: "Infrastructure Specifications" -> Italic + Montserrat
    format_phrase(
        page,
        col_heading_editor,
        COLLAPSIBLE_HEADING,
        "Infrastructure Specifications",
        italic=True,
        font="Montserrat"
    )

    # Style inside Collapsible Body: "Core Pipeline:" -> Bold + Underline + Green
    format_phrase(
        page,
        col_body_editor,
        COLLAPSIBLE_BODY,
        "Core Pipeline:",
        bold=True,
        underline=True,
        color="green"
    )

    # Style inside Collapsible Body: "Kubernetes cluster" -> Bold + Roboto
    format_phrase(
        page,
        col_body_editor,
        COLLAPSIBLE_BODY,
        "Kubernetes cluster",
        bold=True,
        font="Roboto"
    )

    # Style inside Collapsible Body: "telemetry" -> Italic + Blue
    format_phrase(
        page,
        col_body_editor,
        COLLAPSIBLE_BODY,
        "telemetry",
        italic=True,
        color="blue"
    )

    # ========================================================
    # SECTION 4: DIVIDER BLOCK (JUST BELOW COLLAPSIBLE BOX)
    # ========================================================
    print("\n" + "=" * 70)
    print("SECTION 4: INSERTING DIVIDER BLOCK (BELOW COLLAPSIBLE BOX)")
    print("=" * 70)

    insert_divider(page)

    # --------------------------------------------------------
    # Final inspection & HTML summary
    # --------------------------------------------------------
    print_editor_html(hero_editor, label="HERO SECTION HTML")
    print_editor_html(highlights_editor, label="HIGHLIGHTS SECTION HTML")
    print_editor_html(col_heading_editor, label="COLLAPSIBLE HEADING HTML")
    print_editor_html(col_body_editor, label="COLLAPSIBLE BODY HTML")

    dividers = get_all_dividers(page)
    print(f"\n📊 Total divider blocks detected on page: {dividers.count()}")

    print()
    print("=" * 70)
    print("🎉 PROJECT AUTOMATION COMPLETE: 2 Styled Sections + Collapsible Box + Divider Block")
    print("=" * 70)

    try:
        input("\nPress Enter to close...")
    except (KeyboardInterrupt, EOFError):
        pass

    print("Closing browser session...")
    try:
        context.close()
    except Exception:
        # Suppress TargetClosedError if the user already closed the browser manually
        pass

    print("✅ Finished cleanly.")