from playwright.sync_api import sync_playwright


# ==========================================================
# CONFIGURATION
# ==========================================================

SITES_URL = "https://sites.google.com/"
BROWSER_DATA_DIR = "browser-data"
LOGIN_TIMEOUT = 120  # seconds to wait for login and editor loading


# ==========================================================
# OPEN CONTENT BLOCKS
# ==========================================================

def open_content_blocks(page):
    print("\n" + "=" * 70)
    print("OPENING CONTENT BLOCKS")
    print("=" * 70)

    content_blocks = page.locator('[aria-label="Content blocks"]')

    print("Content blocks controls:", content_blocks.count())

    if content_blocks.count() == 0:
        raise Exception("❌ Content blocks button not found")

    content_blocks.first.click()
    page.wait_for_timeout(800)
    print("✅ Content blocks menu opened")


# ==========================================================
# INSERT COLLAPSIBLE GROUP
# ==========================================================

def insert_collapsible_group(page):
    print("\n" + "=" * 70)
    print("INSERTING COLLAPSIBLE GROUP")
    print("=" * 70)

    block = page.locator('[role="menuitem"][aria-label="Collapsible group"]')

    print("Collapsible group count:", block.count())

    if block.count() == 0:
        raise Exception("❌ Collapsible group not found")

    block.first.click()
    page.wait_for_timeout(1500)
    print("✅ Collapsible group inserted")


# ==========================================================
# FIND COLLAPSIBLE GROUPS
# ==========================================================

def get_all_collapsible_groups(page):
    """
    Find all actual collapsible groups on the page.
    Google Sites wraps every section in GROUP.hJDwNd-AhqUyc-uQSCkd,
    but a collapsible group uniquely contains TWO div.j6NFV containers
    (one for heading, one for body).
    """
    all_groups = page.locator('GROUP.hJDwNd-AhqUyc-uQSCkd')
    collapsible = []
    for i in range(all_groups.count()):
        g = all_groups.nth(i)
        if g.locator("div.j6NFV").count() >= 2:
            collapsible.append(g)
    return collapsible


def get_newest_collapsible_group(page):
    groups = get_all_collapsible_groups(page)
    if not groups:
        raise Exception("❌ No collapsible group found on page")
    return groups[-1]


# ==========================================================
# ACTIVATE + WRITE INTO GOOGLE SITES EDITOR
# ==========================================================

def activate_and_write_editor(
    page,
    container,
    text,
    name
):
    print("\n" + "-" * 70)
    print(f"WRITING {name}")
    print("-" * 70)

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
            print(f"Clicking visible editing surface for {name}...")
            layer.first.click()
        else:
            container.click()
        page.wait_for_timeout(400)
        target = editor.first

    if target.get_attribute("contenteditable") != "true":
        container.click()
        page.wait_for_timeout(400)

    print(f"Focusing and typing {name}...")
    target.focus()
    page.wait_for_timeout(200)

    page.keyboard.press("Control+A")
    page.wait_for_timeout(100)

    target.press_sequentially(text, delay=30)
    page.wait_for_timeout(700)

    print(f"✅ {name} inserted")
    print("Result:", repr(target.inner_text()))


# ==========================================================
# WRITE COLLAPSIBLE CONTENT (ANY POSITION)
# ==========================================================

def write_collapsible_content(
    page,
    heading,
    body,
    group=None
):
    """
    Writes into both the heading and the collapsed body section of ANY
    collapsible box on the page, regardless of its position.
    """
    print("\n" + "=" * 70)
    print("WRITING COLLAPSIBLE CONTENT")
    print("=" * 70)

    if group is None:
        group = get_newest_collapsible_group(page)

    containers = group.locator("div.j6NFV")
    if containers.count() < 2:
        raise Exception("❌ Could not find collapsible heading/body editors")

    heading_container = containers.nth(0)
    body_container = containers.nth(1)

    # 1. WRITE HEADING (activates and expands the collapsible group)
    activate_and_write_editor(
        page,
        heading_container,
        heading,
        "HEADING"
    )

    page.wait_for_timeout(500)

    # 2. Ensure body is expanded and visible
    if not body_container.is_visible():
        heading_container.click()
        page.wait_for_timeout(400)

    # 3. WRITE BODY
    activate_and_write_editor(
        page,
        body_container,
        body,
        "BODY"
    )


# ==========================================================
# INSPECT FINAL STATE
# ==========================================================

def inspect_final_state(page):
    print("\n" + "=" * 70)
    print("FINAL STATE")
    print("=" * 70)

    groups = get_all_collapsible_groups(page)
    print(f"Total collapsible groups: {len(groups)}")

    for i, g in enumerate(groups):
        print(f"\nCOLLAPSIBLE GROUP {i + 1}:")
        try:
            print(g.inner_text())
        except Exception as e:
            print("Error:", e)


# ==========================================================
# MAIN
# ==========================================================

if __name__ == "__main__":
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            BROWSER_DATA_DIR,
            headless=False
        )

        page = (
            context.pages[0]
            if context.pages
            else context.new_page()
        )

        # Open Google Sites & smart wait
        page.goto(SITES_URL)
        cb_btn = page.locator('[aria-label="Content blocks"]')
        try:
            cb_btn.first.wait_for(state="visible", timeout=LOGIN_TIMEOUT * 1000)
        except Exception:
            input("👉 Please open your Google Site editor, then press Enter...")

        page.wait_for_timeout(1000)
        print("URL:", page.url)
        print("TITLE:", page.title())

        # Open Content Blocks
        open_content_blocks(page)

        # Insert Collapsible Group
        insert_collapsible_group(page)

        # Write Heading + Body (works at ANY position on page!)
        write_collapsible_content(
            page,
            heading="My Automated Heading",
            body=(
                "This is the automated collapsible body text. "
                "Google Sites should now contain both the heading "
                "and the body inside the collapsible group."
            )
        )

        # Inspect final state
        inspect_final_state(page)

        # Keep browser open
        input("\nPress Enter to close...")
        context.close()