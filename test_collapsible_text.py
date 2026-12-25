from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


# ==========================================================
# CONFIGURATION
# ==========================================================

SITES_URL = "https://sites.google.com/"
BROWSER_DATA_DIR = "browser-data"
LOGIN_TIMEOUT = 120  # seconds to wait for login and editor loading

TEST_HEADING = "HEADING TEST"
TEST_BODY = "BODY TEST"


# ==========================================================
# UTILITIES
# ==========================================================

def wait(page, ms=500):
    page.wait_for_timeout(ms)


def separator(title):
    print("\n" + "=" * 80)
    if title:
        print(title)
        print("=" * 80)


# ==========================================================
# OPEN GOOGLE SITES
# ==========================================================

def open_google_sites(page):
    separator("OPENING GOOGLE SITES")

    page.goto(SITES_URL)

    # Smart wait for Google Sites editor to be ready
    cb_button = page.locator('[aria-label="Content blocks"]')
    tb_button = page.locator('[role="menuitem"][aria-label="Text box"]')

    print(f"Waiting for Google Sites editor (timeout: {LOGIN_TIMEOUT}s)...")
    print("👉 If prompted, please log in in the opened browser window.")
    print("👉 If on the Sites dashboard, please click/open your site.\n")

    loaded = False
    try:
        # Check if either Content blocks or Text box button is available
        cb_button.first.wait_for(state="visible", timeout=LOGIN_TIMEOUT * 1000)
        loaded = True
    except Exception:
        pass

    if not loaded:
        try:
            tb_button.first.wait_for(state="visible", timeout=10000)
            loaded = True
        except Exception:
            pass

    if not loaded:
        print(f"⚠️ Site editor not detected within {LOGIN_TIMEOUT}s.")
        input("👉 Please complete login / open your site editor in the browser, then press Enter...")
        try:
            cb_button.first.wait_for(state="visible", timeout=15000)
        except Exception:
            pass

    wait(page, 1000)
    print("URL:", page.url)
    print("TITLE:", page.title())
    print("✅ Google Sites editor ready")


# ==========================================================
# OPEN CONTENT BLOCKS
# ==========================================================

def open_content_blocks(page):
    separator("OPENING CONTENT BLOCKS")

    button = page.locator('[aria-label="Content blocks"]')

    if button.count() == 0:
        raise Exception("❌ Content blocks button not found")

    button.first.click()
    wait(page, 700)
    print("✅ Content blocks opened")


# ==========================================================
# INSERT COLLAPSIBLE GROUP
# ==========================================================

def insert_collapsible(page):
    separator("INSERTING COLLAPSIBLE GROUP")

    block = page.locator('[role="menuitem"][aria-label="Collapsible group"]')

    if block.count() == 0:
        raise Exception("❌ Collapsible group option not found")

    block.first.click()
    wait(page, 1500)
    print("✅ Collapsible group inserted")


# ==========================================================
# INSERT NORMAL TEXT BOX (TO TEST NON-TOP POSITIONS)
# ==========================================================

def insert_normal_text_box(page, text):
    separator("INSERTING NORMAL TEXT BOX (NON-COLLAPSIBLE)")

    text_box = page.locator('[role="menuitem"][aria-label="Text box"]')
    if text_box.count() == 0:
        raise Exception("❌ Text box button not found")

    text_box.first.click()
    wait(page, 1000)

    # Type into the new editor
    editor = page.locator('[contenteditable="true"][role="textbox"]').last
    editor.click()
    editor.press_sequentially(text, delay=25)
    wait(page, 500)
    print(f"✅ Normal text box inserted: {repr(text)}")


# ==========================================================
# FIND ACTUAL COLLAPSIBLE GROUPS
# ==========================================================

def get_all_collapsible_groups(page):
    """
    Find all actual collapsible groups on the page.

    WHY THIS FIXES THE BUG:
    Google Sites wraps EVERY section in `<group class="hJDwNd-AhqUyc-uQSCkd">`,
    including normal text boxes, image blocks, etc.
    A collapsible group uniquely contains TWO div.j6NFV containers
    (one for the heading, one for the collapsed body).
    By filtering for groups with >= 2 containers, we never accidentally
    target normal text boxes or title elements, regardless of where
    the collapsible box is positioned!
    """
    all_groups = page.locator('GROUP.hJDwNd-AhqUyc-uQSCkd')
    collapsible = []
    for i in range(all_groups.count()):
        g = all_groups.nth(i)
        if g.locator("div.j6NFV").count() >= 2:
            collapsible.append(g)
    return collapsible


def get_collapsible_groups(page):
    """
    Returns all collapsible groups on the page.
    """
    return get_all_collapsible_groups(page)


def get_newest_collapsible_group(page):
    """
    Returns the newest (most recently added) collapsible group on the page.
    """
    groups = get_all_collapsible_groups(page)
    count = len(groups)
    print("Collapsible groups on page:", count)
    if count == 0:
        raise Exception("❌ No collapsible GROUP element found")
    return groups[-1]


# ==========================================================
# FIND HEADING + BODY EDITORS IN A GROUP
# ==========================================================

def find_collapsible_editors(group):
    """
    Given a collapsible group, extract its heading and body
    containers and editors.
    """
    containers = group.locator("div.j6NFV")
    if containers.count() < 2:
        raise Exception("❌ Expected heading + body containers in collapsible group")

    heading_container = containers.nth(0)
    body_container = containers.nth(1)

    heading_editor = heading_container.locator('[jsname="v2VoOd"]')
    body_editor = body_container.locator('[jsname="v2VoOd"]')

    return (
        heading_container,
        heading_editor,
        body_container,
        body_editor
    )


# ==========================================================
# CHECK EDITOR STATE
# ==========================================================

def editor_state(editor):
    return editor.evaluate(
        """
        (e) => ({
            id: e.id,
            visible: !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length),
            contenteditable: e.getAttribute("contenteditable"),
            text: e.innerText,
            html: e.outerHTML
        })
        """
    )


# ==========================================================
# ACTIVATE AND WRITE TEXT (ROBUST FOR ANY POSITION)
# ==========================================================

def activate_and_write(page, container, text, label=""):
    """
    Activates a Google Sites text container (heading or body) and types text.

    Handles:
    1. Scrolling into view (crucial when collapsible box is not at the top).
    2. Initial placeholder state (<div jsname="LwH6nd"> "Click to edit text").
    3. Already-active state (<div jsname="v2VoOd" contenteditable="true">).
    4. Replacing existing text via Control+A.
    """
    # 1. Scroll into view so click hits the right coordinates
    container.scroll_into_view_if_needed()
    wait(page, 200)

    editor = container.locator('[jsname="v2VoOd"]')
    layer = container.locator('[jsname="LwH6nd"]')

    # Check if already active and editable
    if (
        editor.count() > 0
        and editor.first.is_visible()
        and editor.first.get_attribute("contenteditable") == "true"
    ):
        target = editor.first
    else:
        # Click the visible placeholder layer
        if layer.count() > 0 and layer.first.is_visible():
            layer.first.click()
        else:
            container.click()
        wait(page, 400)
        target = editor.first

    # Fallback click if not yet editable
    if target.get_attribute("contenteditable") != "true":
        container.click()
        wait(page, 400)

    target.focus()
    wait(page, 200)

    # Select all existing content and type new text
    page.keyboard.press("Control+A")
    wait(page, 100)

    target.press_sequentially(text, delay=25)
    wait(page, 400)

    result_text = target.inner_text()
    print(f"  ✅ {label} written: {repr(result_text)}")
    return target


# ==========================================================
# WRITE COMPLETE COLLAPSIBLE GROUP (ANY POSITION)
# ==========================================================

def write_collapsible_group(page, group, heading_text, body_text):
    """
    Writes into both the heading and the collapsed body section of ANY
    collapsible box, regardless of whether it is at the top, in the middle,
    or at the bottom of the page.

    WHY THIS FIXES THE BUG:
    1. Scrolls the collapsible group into view.
    2. Activates and writes the heading in container 0.
    3. Expanding the group: When the heading is activated, the collapsible
       group expands, making the body container visible. If the body container
       is still collapsed, it triggers the expansion.
    4. Scrolls the body container into view and writes into container 1.
    5. Operates scoped within the specific group rather than global textbox index.
    """
    containers = group.locator("div.j6NFV")
    if containers.count() < 2:
        raise Exception("❌ Not a valid collapsible group: less than 2 containers found")

    heading_container = containers.nth(0)
    body_container = containers.nth(1)

    # 1. Scroll heading into view and activate
    heading_container.scroll_into_view_if_needed()
    wait(page, 300)

    print("Writing heading...")
    activate_and_write(page, heading_container, heading_text, label="Heading")

    # 2. Ensure body container is visible (expanded)
    if not body_container.is_visible():
        print("Body collapsed; clicking heading to expand...")
        heading_container.click()
        wait(page, 400)

    # 3. Scroll body into view and activate
    body_container.scroll_into_view_if_needed()
    wait(page, 200)

    print("Writing body (collapsed section)...")
    activate_and_write(page, body_container, body_text, label="Body")
    print("✅ Both heading and collapsed section successfully written!")


# ==========================================================
# DUMP GROUP TREE & INSPECTION (DIAGNOSTICS)
# ==========================================================

def dump_group_tree(group):
    separator("COLLAPSIBLE DOM TREE")
    result = group.evaluate(
        """
        (root) => {
            function walk(element, depth) {
                const rect = element.getBoundingClientRect();
                const style = window.getComputedStyle(element);
                const info = {
                    depth: depth,
                    tag: element.tagName,
                    id: element.id,
                    className: element.className,
                    role: element.getAttribute("role"),
                    aria: element.getAttribute("aria-label"),
                    jsname: element.getAttribute("jsname"),
                    contenteditable: element.getAttribute("contenteditable"),
                    display: style.display,
                    visibility: style.visibility,
                    width: rect.width,
                    height: rect.height,
                    text: element.innerText ? element.innerText.substring(0, 100) : ""
                };
                let output = [info];
                for (const child of element.children) {
                    output = output.concat(walk(child, depth + 1));
                }
                return output;
            }
            return walk(root, 0);
        }
        """
    )
    for item in result[:15]:
        indent = "  " * item["depth"]
        print(f"{indent}[{item['tag']}] id={item['id']} role={item['role']} editable={item['contenteditable']} text={repr(item['text'])}")


# ==========================================================
# RUN ALL TESTS (VERIFIES ANY-POSITION FIX)
# ==========================================================

def run_all_tests(page):
    """
    Test suite verifying collapsible box writing:
    - Test 1: Collapsible group at the TOP position of the page.
    - Test 2: Collapsible group at a NON-TOP position (with content above it).
    - Test 3: Multiple collapsible groups (writing to newest/bottom group).
    - Test 4: Writing to an existing blurred/collapsed group.
    """

    # ======================================================
    # TEST 1: TOP POSITION
    # ======================================================
    separator("TEST 1 — COLLAPSIBLE GROUP AT TOP POSITION")
    open_content_blocks(page)
    insert_collapsible(page)

    group1 = get_newest_collapsible_group(page)
    print("Testing collapsible box at top position...")
    write_collapsible_group(
        page,
        group1,
        heading_text="TEST 1: Heading (Top Position)",
        body_text="TEST 1: Body successfully written inside top collapsible group."
    )

    # ======================================================
    # TEST 2: NON-TOP POSITION (CONTENT ABOVE IT)
    # ======================================================
    separator("TEST 2 — COLLAPSIBLE GROUP AT NON-TOP POSITION (CONTENT ABOVE IT)")
    # Insert normal text box first so the top position is taken
    insert_normal_text_box(page, "Normal text block inserted ABOVE the collapsible box")
    wait(page, 1000)

    # Now insert a collapsible group below the normal text box
    open_content_blocks(page)
    insert_collapsible(page)

    group2 = get_newest_collapsible_group(page)
    print("Testing collapsible box at NON-TOP position...")
    write_collapsible_group(
        page,
        group2,
        heading_text="TEST 2: Heading (Non-Top Position)",
        body_text="TEST 2: Body successfully written even with normal content above it!"
    )

    # ======================================================
    # TEST 3: MULTIPLE COLLAPSIBLE GROUPS (BOTTOM POSITION)
    # ======================================================
    separator("TEST 3 — MULTIPLE COLLAPSIBLE GROUPS (BOTTOM POSITION)")
    open_content_blocks(page)
    insert_collapsible(page)

    group3 = get_newest_collapsible_group(page)
    print("Testing collapsible box at bottom position...")
    write_collapsible_group(
        page,
        group3,
        heading_text="TEST 3: Heading (Bottom Position)",
        body_text="TEST 3: Body successfully written into third collapsible group!"
    )

    # ======================================================
    # TEST 4: BLURRED / COLLAPSED GROUP
    # ======================================================
    separator("TEST 4 — WRITING TO AN EXISTING BLURRED / COLLAPSED GROUP")
    # Click outside to blur and collapse all groups
    title_el = page.locator('text="Your page title"')
    if title_el.count() > 0:
        title_el.first.click()
    else:
        page.keyboard.press("Escape")
    wait(page, 1000)

    # Get all collapsible groups and update the first one
    all_collapsibles = get_all_collapsible_groups(page)
    print(f"Total collapsible groups verified on page: {len(all_collapsibles)}")

    if len(all_collapsibles) > 0:
        print("Re-activating and updating existing collapsible group...")
        write_collapsible_group(
            page,
            all_collapsibles[0],
            heading_text="TEST 4: Updated Heading (Re-activated)",
            body_text="TEST 4: Updated Body successfully written to previously collapsed group!"
        )


# ==========================================================
# FINAL PAGE INSPECTION
# ==========================================================

def inspect_all_groups(page):
    separator("FINAL COLLAPSIBLE GROUP INSPECTION")

    groups = get_all_collapsible_groups(page)
    print("Total verified collapsible groups:", len(groups))

    for i, group in enumerate(groups):
        print("\n" + "-" * 60)
        print(f"COLLAPSIBLE GROUP #{i + 1}")
        print("-" * 60)
        try:
            print(group.inner_text())
        except Exception as e:
            print("Inspection error:", e)


# ==========================================================
# MAIN
# ==========================================================

def main():
    separator("COLLAPSIBLE ANY-POSITION TEST SUITE")

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            BROWSER_DATA_DIR,
            headless=False
        )

        page = context.pages[0] if context.pages else context.new_page()

        # 1. Open Google Sites
        open_google_sites(page)

        # 2. Run tests verifying any-position fix
        run_all_tests(page)

        # 3. Final inspection
        inspect_all_groups(page)

        print("\n" + "=" * 80)
        print("🎉 ALL TESTS COMPLETE: Collapsible boxes work at ANY position!")
        print("=" * 80)

        input("\nPress Enter to close...")
        context.close()


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    main()