from playwright.sync_api import sync_playwright


# ==========================================================
# OPEN CONTENT BLOCKS
# ==========================================================

def open_content_blocks(page):
    """
    Open the Google Sites Content blocks menu.
    """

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

    page.wait_for_timeout(800)

    print(
        "✅ Content blocks menu opened"
    )


# ==========================================================
# FIND CONTENT BLOCK
# ==========================================================

def get_content_block(page, name):
    """
    Find a specific Google Sites content block
    using its aria-label.
    """

    block = page.locator(
        f'[role="menuitem"][aria-label="{name}"]'
    )

    print(
        f"{name} count:",
        block.count()
    )

    if block.count() == 0:
        raise Exception(
            f"❌ Content block not found: {name}"
        )

    return block.first


# ==========================================================
# INSERT CONTENT BLOCK
# ==========================================================

def insert_content_block(page, name):
    """
    Insert a Google Sites content block.
    """

    open_content_blocks(page)

    block = get_content_block(
        page,
        name
    )

    print("\n" + "=" * 70)
    print(
        f"INSERTING CONTENT BLOCK: {name.upper()}"
    )
    print("=" * 70)

    print("\nBLOCK HTML:")

    print(
        block.evaluate(
            "(e) => e.outerHTML"
        )
    )

    print(
        f"\nClicking '{name}'..."
    )

    block.click()

    page.wait_for_timeout(
        1500
    )

    print(
        f"✅ '{name}' clicked"
    )


# ==========================================================
# INSPECT PAGE
# ==========================================================

def inspect_page(page):

    print("\n" + "=" * 70)
    print("INSPECTING PAGE AFTER INSERTION")
    print("=" * 70)

    # ------------------------------------------------------
    # Contenteditable editors
    # ------------------------------------------------------

    editors = page.locator(
        '[contenteditable="true"]'
    )

    print(
        "\nContenteditable elements:",
        editors.count()
    )

    for i in range(editors.count()):

        try:

            print(
                f"\n--- EDITOR {i} ---"
            )

            print(
                editors.nth(i).evaluate(
                    "(e) => e.outerHTML"
                )
            )

        except Exception as e:

            print(
                "Could not inspect editor:",
                e
            )

    # ------------------------------------------------------
    # Textboxes
    # ------------------------------------------------------

    textboxes = page.locator(
        '[role="textbox"]'
    )

    print(
        "\nRole=textbox count:",
        textboxes.count()
    )

    for i in range(textboxes.count()):

        try:

            print(
                f"\n--- TEXTBOX {i} ---"
            )

            print(
                "ARIA:",
                textboxes.nth(i).get_attribute(
                    "aria-label"
                )
            )

            print(
                textboxes.nth(i).evaluate(
                    "(e) => e.outerHTML"
                )
            )

        except:
            pass

    # ------------------------------------------------------
    # Buttons
    # ------------------------------------------------------

    buttons = page.locator(
        "button"
    )

    print(
        "\nButton count:",
        buttons.count()
    )

    # Only print buttons that look relevant
    for i in range(buttons.count()):

        try:

            button = buttons.nth(i)

            aria = button.get_attribute(
                "aria-label"
            )

            text = button.inner_text().strip()

            if aria or text:

                if (
                    "collaps" in str(aria).lower()
                    or "collaps" in text.lower()
                    or "expand" in str(aria).lower()
                    or "expand" in text.lower()
                ):

                    print(
                        f"\nBUTTON {i}"
                    )

                    print(
                        "ARIA:",
                        aria
                    )

                    print(
                        "TEXT:",
                        text
                    )

                    print(
                        button.evaluate(
                            "(e) => e.outerHTML"
                        )
                    )

        except:
            pass


# ==========================================================
# MAIN
# ==========================================================

with sync_playwright() as p:

    context = p.chromium.launch_persistent_context(
        "browser-data",
        headless=False
    )

    page = (
        context.pages[0]
        if context.pages
        else context.new_page()
    )

    # ------------------------------------------------------
    # Open Google Sites
    # ------------------------------------------------------

    page.goto(
        "https://sites.google.com/"
    )

    page.wait_for_timeout(
        8000
    )

    print(
        "URL:",
        page.url
    )

    print(
        "TITLE:",
        page.title()
    )

    # ------------------------------------------------------
    # Create initial text box
    # ------------------------------------------------------

    text_box = page.locator(
        '[role="menuitem"][aria-label="Text box"]'
    )

    print(
        "Text box count:",
        text_box.count()
    )

    if text_box.count() == 0:

        raise Exception(
            "❌ Text box not found"
        )

    text_box.first.click()

    page.wait_for_timeout(
        1000
    )

    # ------------------------------------------------------
    # Find editor
    # ------------------------------------------------------

    editor = page.locator(
        '[contenteditable="true"][role="textbox"]'
    )

    print(
        "Editor count:",
        editor.count()
    )

    if editor.count() == 0:

        raise Exception(
            "❌ Editor not found"
        )

    # ------------------------------------------------------
    # Insert text
    # ------------------------------------------------------

    editor.first.click()

    editor.first.press_sequentially(
        "Google Sites Automation Test",
        delay=30
    )

    print(
        "✅ Text inserted"
    )

    page.wait_for_timeout(
        500
    )

    # ------------------------------------------------------
    # Insert Collapsible Group
    # ------------------------------------------------------

    insert_content_block(
        page,
        "Collapsible group"
    )

    # ------------------------------------------------------
    # Inspect what Google Sites created
    # ------------------------------------------------------

    inspect_page(
        page
    )

    # ------------------------------------------------------
    # Keep browser open
    # ------------------------------------------------------

    input(
        "\nPress Enter to close..."
    )

    context.close()