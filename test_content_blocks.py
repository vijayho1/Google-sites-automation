from playwright.sync_api import sync_playwright


# ==========================================================
# CONFIGURATION
# ==========================================================

SITES_URL = "https://sites.google.com/"

BROWSER_DATA_DIR = "browser-data"

NORMAL_TEXT = (
    "This is a normal Google Sites text box "
    "created automatically using Playwright."
)

COLLAPSIBLE_HEADING = "My Automated Heading"

COLLAPSIBLE_BODY = (
    "This is the content inside the collapsible group. "
    "It was inserted automatically using Playwright."
)


# ==========================================================
# UTILITY
# ==========================================================

def wait(page, milliseconds=500):
    """
    Small wrapper around Playwright's wait_for_timeout().
    """

    page.wait_for_timeout(milliseconds)


# ==========================================================
# GOOGLE SITES NAVIGATION
# ==========================================================

def open_google_sites(page):

    print("\n" + "=" * 70)
    print("OPENING GOOGLE SITES")
    print("=" * 70)

    page.goto(SITES_URL)

    wait(page, 8000)

    print("URL:", page.url)
    print("TITLE:", page.title())


# ==========================================================
# NORMAL TEXT BOX
# ==========================================================

def open_text_box_tool(page):

    print("\n" + "=" * 70)
    print("OPENING TEXT BOX TOOL")
    print("=" * 70)

    text_box = page.locator(
        '[role="menuitem"][aria-label="Text box"]'
    )

    print(
        "Text box controls:",
        text_box.count()
    )

    if text_box.count() == 0:

        raise Exception(
            "❌ Text box button not found"
        )

    text_box.first.click()

    wait(page, 800)

    print("✅ Text box tool activated")


def get_active_editor(page):

    """
    Find the currently active Google Sites text editor.

    Google Sites creates:

        contenteditable="true"
        role="textbox"
    """

    editors = page.locator(
        '[contenteditable="true"][role="textbox"]'
    )

    print(
        "Active editors:",
        editors.count()
    )

    if editors.count() == 0:

        raise Exception(
            "❌ No active Google Sites editor found"
        )

    return editors.last


def insert_normal_text_box(page, text):

    print("\n" + "=" * 70)
    print("INSERTING NORMAL TEXT BOX")
    print("=" * 70)

    # ------------------------------------------------------
    # Open text box tool
    # ------------------------------------------------------

    open_text_box_tool(page)

    # ------------------------------------------------------
    # Find active editor
    # ------------------------------------------------------

    editor = get_active_editor(page)

    # ------------------------------------------------------
    # Click editor
    # ------------------------------------------------------

    editor.click()

    wait(page, 200)

    # ------------------------------------------------------
    # Type text
    # ------------------------------------------------------

    editor.press_sequentially(
        text,
        delay=30
    )

    wait(page, 700)

    print("✅ Normal text box inserted")

    print(
        "Result:",
        repr(editor.inner_text())
    )


# ==========================================================
# CONTENT BLOCKS
# ==========================================================

def open_content_blocks(page):

    print("\n" + "=" * 70)
    print("OPENING CONTENT BLOCKS")
    print("=" * 70)

    content_blocks = page.locator(
        '[aria-label="Content blocks"]'
    )

    print(
        "Content blocks controls:",
        content_blocks.count()
    )

    if content_blocks.count() == 0:

        raise Exception(
            "❌ Content blocks button not found"
        )

    content_blocks.first.click()

    wait(page, 800)

    print(
        "✅ Content blocks menu opened"
    )


# ==========================================================
# INSERT COLLAPSIBLE GROUP
# ==========================================================

def insert_collapsible_group(page):

    print("\n" + "=" * 70)
    print("INSERTING COLLAPSIBLE GROUP")
    print("=" * 70)

    block = page.locator(
        '[role="menuitem"][aria-label="Collapsible group"]'
    )

    print(
        "Collapsible group count:",
        block.count()
    )

    if block.count() == 0:

        raise Exception(
            "❌ Collapsible group not found"
        )

    block.first.click()

    wait(page, 1500)

    print(
        "✅ Collapsible group inserted"
    )


# ==========================================================
# GET COLLAPSIBLE EDITORS
# ==========================================================

def get_collapsible_editors(page):

    """
    After inserting a collapsible group, Google Sites
    creates three textbox elements:

        TEXTBOX 0
            Page title

        TEXTBOX 1
            Collapsible heading

        TEXTBOX 2
            Collapsible body

    Initially the heading/body editors are hidden.
    """

    print("\n" + "=" * 70)
    print("FINDING COLLAPSIBLE EDITORS")
    print("=" * 70)

    textboxes = page.locator(
        '[role="textbox"]'
    )

    print(
        "Textbox count:",
        textboxes.count()
    )

    if textboxes.count() < 3:

        raise Exception(
            "❌ Could not find collapsible editors"
        )

    # ------------------------------------------------------
    # Debug information
    # ------------------------------------------------------

    for i in range(
        textboxes.count()
    ):

        textbox = textboxes.nth(i)

        try:

            print(
                "\n" + "-" * 60
            )

            print(
                f"TEXTBOX {i}"
            )

            print(
                "Visible:",
                textbox.is_visible()
            )

            print(
                "Contenteditable:",
                textbox.get_attribute(
                    "contenteditable"
                )
            )

            print(
                "Text:",
                repr(
                    textbox.inner_text()
                )
            )

        except Exception as e:

            print(
                "Inspection error:",
                e
            )

    # ------------------------------------------------------
    # Based on our working test
    # ------------------------------------------------------

    heading_editor = textboxes.nth(1)

    body_editor = textboxes.nth(2)

    return (
        heading_editor,
        body_editor
    )


# ==========================================================
# ACTIVATE GOOGLE SITES EDITOR
# ==========================================================

def activate_editor(
    page,
    editor,
    name
):

    print("\n" + "-" * 70)
    print(
        f"ACTIVATING {name}"
    )
    print("-" * 70)

    # ------------------------------------------------------
    # Show initial state
    # ------------------------------------------------------

    print(
        "\nEDITOR BEFORE ACTIVATION:"
    )

    print(
        editor.evaluate(
            "(e) => e.outerHTML"
        )
    )

    print(
        "\nContenteditable:",
        editor.get_attribute(
            "contenteditable"
        )
    )

    print(
        "Visible:",
        editor.is_visible()
    )

    # ======================================================
    # IMPORTANT PART
    #
    # The editor itself is hidden.
    #
    # Example:
    #
    # <div
    #     contenteditable="false"
    #     style="display:none"
    # >
    #
    # The parent is:
    #
    # <div class="j6NFV VIAJYb">
    #
    # and contains:
    #
    # "Click to edit text"
    #
    # Clicking that parent activates the real editor.
    # ======================================================

    surface = editor.locator(
        ".."
    )

    print(
        "\nSURFACE:"
    )

    print(
        "Visible:",
        surface.is_visible()
    )

    print(
        "Text:",
        repr(
            surface.inner_text()
        )
    )

    print(
        "HTML:",
        surface.evaluate(
            "(e) => e.outerHTML"
        )
    )

    # ------------------------------------------------------
    # Click visible editing surface
    # ------------------------------------------------------

    print(
        "\nClicking visible editing surface..."
    )

    surface.click()

    wait(page, 500)

    # ------------------------------------------------------
    # Verify activation
    # ------------------------------------------------------

    print(
        "\nEDITOR AFTER ACTIVATION:"
    )

    print(
        "Visible:",
        editor.is_visible()
    )

    print(
        "Contenteditable:",
        editor.get_attribute(
            "contenteditable"
        )
    )

    print(
        "HTML:",
        editor.evaluate(
            "(e) => e.outerHTML"
        )
    )

    # ------------------------------------------------------
    # Validation
    # ------------------------------------------------------

    if not editor.is_visible():

        raise Exception(
            f"❌ {name} editor did not become visible"
        )

    if editor.get_attribute(
        "contenteditable"
    ) != "true":

        raise Exception(
            f"❌ {name} editor did not become editable"
        )

    print(
        f"✅ {name} editor activated"
    )

    return editor


# ==========================================================
# WRITE INTO EDITOR
# ==========================================================

def write_into_editor(
    page,
    editor,
    text,
    name
):

    print("\n" + "=" * 70)
    print(
        f"WRITING {name}"
    )
    print("=" * 70)

    # ------------------------------------------------------
    # Activate editor
    # ------------------------------------------------------

    editor = activate_editor(
        page,
        editor,
        name
    )

    # ------------------------------------------------------
    # Click actual editor
    # ------------------------------------------------------

    editor.click()

    wait(page, 200)

    # ------------------------------------------------------
    # Select existing content
    # ------------------------------------------------------

    page.keyboard.press(
        "Control+A"
    )

    wait(page, 100)

    # ------------------------------------------------------
    # Type new content
    # ------------------------------------------------------

    print(
        f"Typing {name}..."
    )

    editor.press_sequentially(
        text,
        delay=30
    )

    wait(page, 700)

    print(
        f"✅ {name} inserted"
    )

    print(
        "Result:",
        repr(
            editor.inner_text()
        )
    )


# ==========================================================
# WRITE COLLAPSIBLE CONTENT
# ==========================================================

def write_collapsible_content(
    page,
    heading,
    body
):

    print("\n" + "=" * 70)
    print("CONFIGURING COLLAPSIBLE CONTENT")
    print("=" * 70)

    # ------------------------------------------------------
    # Find heading and body
    # ------------------------------------------------------

    (
        heading_editor,
        body_editor
    ) = get_collapsible_editors(page)

    # ------------------------------------------------------
    # Write heading
    # ------------------------------------------------------

    write_into_editor(
        page,
        heading_editor,
        heading,
        "COLLAPSIBLE HEADING"
    )

    wait(page, 700)

    # ------------------------------------------------------
    # Write body
    # ------------------------------------------------------

    write_into_editor(
        page,
        body_editor,
        body,
        "COLLAPSIBLE BODY"
    )

    wait(page, 1000)

    print(
        "\n✅ Collapsible content configured"
    )


# ==========================================================
# INSERT COMPLETE COLLAPSIBLE BLOCK
# ==========================================================

def insert_collapsible_block(
    page,
    heading,
    body
):

    """
    Complete collapsible block workflow:

        1. Open Content Blocks
        2. Insert Collapsible Group
        3. Locate heading/body
        4. Activate heading
        5. Write heading
        6. Activate body
        7. Write body
    """

    open_content_blocks(page)

    insert_collapsible_group(page)

    write_collapsible_content(
        page,
        heading,
        body
    )


# ==========================================================
# INSPECT FINAL TEXTBOXES
# ==========================================================

def inspect_final_state(page):

    print("\n" + "=" * 70)
    print("FINAL STATE")
    print("=" * 70)

    textboxes = page.locator(
        '[role="textbox"]'
    )

    print(
        "Textbox count:",
        textboxes.count()
    )

    for i in range(
        textboxes.count()
    ):

        textbox = textboxes.nth(i)

        try:

            print(
                "\n" + "-" * 60
            )

            print(
                f"TEXTBOX {i}"
            )

            print(
                "ARIA:",
                repr(
                    textbox.get_attribute(
                        "aria-label"
                    )
                )
            )

            print(
                "Visible:",
                textbox.is_visible()
            )

            print(
                "Contenteditable:",
                textbox.get_attribute(
                    "contenteditable"
                )
            )

            print(
                "Text:",
                repr(
                    textbox.inner_text()
                )
            )

        except Exception as e:

            print(
                "Inspection error:",
                e
            )


# ==========================================================
# MAIN
# ==========================================================

def main():

    with sync_playwright() as p:

        # --------------------------------------------------
        # Persistent browser
        # --------------------------------------------------

        context = p.chromium.launch_persistent_context(
            BROWSER_DATA_DIR,
            headless=False
        )

        # --------------------------------------------------
        # Existing page or new page
        # --------------------------------------------------

        page = (
            context.pages[0]
            if context.pages
            else context.new_page()
        )

        # --------------------------------------------------
        # Open Google Sites
        # --------------------------------------------------

        open_google_sites(page)

        # ==================================================
        # TEST 1
        # NORMAL TEXT BOX
        # ==================================================

        insert_normal_text_box(
            page,
            NORMAL_TEXT
        )

        wait(page, 1000)

        # ==================================================
        # TEST 2
        # COLLAPSIBLE GROUP
        # ==================================================

        insert_collapsible_block(
            page,
            COLLAPSIBLE_HEADING,
            COLLAPSIBLE_BODY
        )

        # ==================================================
        # FINAL INSPECTION
        # ==================================================

        inspect_final_state(page)

        # --------------------------------------------------
        # Keep browser open
        # --------------------------------------------------

        input(
            "\nPress Enter to close..."
        )

        context.close()


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    main()
