from playwright.sync_api import sync_playwright


with sync_playwright() as p:

    context = p.chromium.launch_persistent_context(
        "browser-data",
        headless=False
    )

    page = context.pages[0] if context.pages else context.new_page()

    page.goto("https://sites.google.com/")
    page.wait_for_timeout(8000)

    # ==========================================================
    # 1. CREATE TEXT BOX
    # ==========================================================

    text_box = page.locator(
        '[role="menuitem"][aria-label="Text box"]'
    )

    print("Text box count:", text_box.count())

    if text_box.count() == 0:
        print("❌ Text box not found")
        input("Press Enter...")
        context.close()
        exit()

    text_box.first.click()
    page.wait_for_timeout(1000)

    # ==========================================================
    # 2. FIND EDITOR
    # ==========================================================

    editor = page.locator(
        '[contenteditable="true"][role="textbox"]'
    )

    print("Editor count:", editor.count())

    if editor.count() == 0:
        print("❌ Editor not found")
        input("Press Enter...")
        context.close()
        exit()

    # ==========================================================
    # 3. INSERT TEXT
    # ==========================================================

    editor.first.click()

    editor.first.press_sequentially(
        "Google Sites Automation Test",
        delay=30
    )

    print("✅ Text inserted")

    page.wait_for_timeout(500)

    # ==========================================================
    # 4. SELECT ALL + BOLD
    # ==========================================================

    editor.first.click()

    page.keyboard.press("Control+A")

    page.wait_for_timeout(300)

    bold = page.get_by_role(
        "button",
        name="Bold"
    )

    if bold.count() > 0:
        bold.first.click()
        print("✅ Bold applied")

    page.wait_for_timeout(500)

    # ==========================================================
    # HELPER: SELECT TEXT
    # ==========================================================

    def select_text():

        editor.first.click()

        page.keyboard.press("Control+A")

        page.wait_for_timeout(300)

        print(
            "Selection:",
            page.evaluate("""
                () => ({
                    text: window.getSelection().toString(),
                    rangeCount: window.getSelection().rangeCount
                })
            """)
        )

    # ==========================================================
    # HELPER: OPEN FONT MENU
    # ==========================================================

    def open_font_menu():

        select_text()

        font_button = page.locator(
            '[aria-label="Lato"]'
        )

        print(
            "Lato controls:",
            font_button.count()
        )

        for i in range(font_button.count()):

            try:

                if font_button.nth(i).is_visible():

                    font_button.nth(i).click()

                    print("✅ Font menu opened")

                    page.wait_for_timeout(700)

                    return True

            except Exception as e:
                print("Font button error:", e)

        print("❌ Could not open font menu")

        return False

    # ==========================================================
    # HELPER: CHECK FONT
    # ==========================================================

    def check_font():

        html = editor.first.evaluate(
            "(el) => el.outerHTML"
        )

        print("\nEDITOR HTML:")
        print(html)

        return "docs-Lexend" in html

    # ==========================================================
    # ATTEMPT 1
    # ACTUAL ACTION ELEMENT
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ATTEMPT 1 — ACTION ELEMENT")
    print("=" * 70)

    if open_font_menu():

        lexend = page.locator(
            '[data-action-id="docs-font-family-polymorphic-Lexend--Menu"]'
        )

        print(
            "Lexend action elements:",
            lexend.count()
        )

        if lexend.count() > 0:

            action = lexend.first

            print(
                "\nACTION HTML:\n",
                action.evaluate(
                    "(e) => e.outerHTML"
                )
            )

            try:

                action.click(
                    force=True
                )

                print("✓ force=True click executed")

            except Exception as e:

                print("❌ force click failed:", e)

            page.wait_for_timeout(1500)

            if check_font():

                print("🔥🔥 SUCCESS — ACTION ELEMENT")
                input("Press Enter to close...")
                context.close()
                exit()

    # ==========================================================
    # ATTEMPT 2
    # PARENT LAYER
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ATTEMPT 2 — PARENT LAYER")
    print("=" * 70)

    if open_font_menu():

        lexend = page.locator(
            '[data-action-id="docs-font-family-polymorphic-Lexend--Menu"]'
        )

        if lexend.count() > 0:

            parent = lexend.first.locator(
                ":scope > .jO7h3c"
            )

            print(
                "Parent count:",
                parent.count()
            )

            if parent.count() > 0:

                print(
                    "\nPARENT HTML:\n",
                    parent.first.evaluate(
                        "(e) => e.outerHTML"
                    )
                )

                try:

                    parent.first.click(
                        force=True
                    )

                    print(
                        "✓ Parent force click executed"
                    )

                except Exception as e:

                    print(
                        "❌ Parent click failed:",
                        e
                    )

                page.wait_for_timeout(1500)

                if check_font():

                    print("🔥🔥 SUCCESS — PARENT LAYER")
                    input("Press Enter to close...")
                    context.close()
                    exit()

    # ==========================================================
    # ATTEMPT 3
    # TEXT LAYER
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ATTEMPT 3 — TEXT LAYER")
    print("=" * 70)

    if open_font_menu():

        lexend_text = page.locator(
            '[data-action-id="docs-font-family-polymorphic-Lexend--Menu"] '
            '.CNa0Bc'
        )

        print(
            "Lexend text elements:",
            lexend_text.count()
        )

        if lexend_text.count() > 0:

            print(
                "\nTEXT HTML:\n",
                lexend_text.first.evaluate(
                    "(e) => e.outerHTML"
                )
            )

            try:

                lexend_text.first.click(
                    force=True
                )

                print(
                    "✓ Text layer force click executed"
                )

            except Exception as e:

                print(
                    "❌ Text click failed:",
                    e
                )

            page.wait_for_timeout(1500)

            if check_font():

                print("🔥🔥 SUCCESS — TEXT LAYER")
                input("Press Enter to close...")
                context.close()
                exit()

    # ==========================================================
    # ATTEMPT 4
    # MOUSE CLICK AT ACTION ELEMENT CENTER
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ATTEMPT 4 — MOUSE CLICK COORDINATES")
    print("=" * 70)

    if open_font_menu():

        lexend = page.locator(
            '[data-action-id="docs-font-family-polymorphic-Lexend--Menu"]'
        )

        if lexend.count() > 0:

            box = lexend.first.bounding_box()

            print(
                "Bounding box:",
                box
            )

            if box:

                x = box["x"] + box["width"] / 2
                y = box["y"] + box["height"] / 2

                print(
                    f"Clicking coordinates: {x}, {y}"
                )

                page.mouse.click(
                    x,
                    y
                )

                print(
                    "✓ Mouse coordinate click executed"
                )

                page.wait_for_timeout(1500)

                if check_font():

                    print(
                        "🔥🔥 SUCCESS — COORDINATE CLICK"
                    )

                    input("Press Enter to close...")
                    context.close()
                    exit()

    # ==========================================================
    # ATTEMPT 5
    # MOUSE CLICK TEXT CENTER
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ATTEMPT 5 — MOUSE CLICK TEXT CENTER")
    print("=" * 70)

    if open_font_menu():

        lexend_text = page.locator(
            '[data-action-id="docs-font-family-polymorphic-Lexend--Menu"] '
            '.CNa0Bc'
        )

        if lexend_text.count() > 0:

            box = lexend_text.first.bounding_box()

            print(
                "Text bounding box:",
                box
            )

            if box:

                x = box["x"] + box["width"] / 2
                y = box["y"] + box["height"] / 2

                print(
                    f"Clicking text coordinates: {x}, {y}"
                )

                page.mouse.click(
                    x,
                    y
                )

                print(
                    "✓ Text coordinate click executed"
                )

                page.wait_for_timeout(1500)

                if check_font():

                    print(
                        "🔥🔥 SUCCESS — TEXT COORDINATE"
                    )

                    input("Press Enter to close...")
                    context.close()
                    exit()

    # ==========================================================
    # ATTEMPT 6
    # JAVASCRIPT CLICK ON EVERY LAYER
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ATTEMPT 6 — JAVASCRIPT CLICK EVERY LAYER")
    print("=" * 70)

    if open_font_menu():

        lexend = page.locator(
            '[data-action-id="docs-font-family-polymorphic-Lexend--Menu"]'
        )

        if lexend.count() > 0:

            action = lexend.first

            # --------------------------------------------------
            # Layer 1: action
            # --------------------------------------------------

            print("\nJS CLICK — ACTION")

            action.evaluate(
                "(e) => e.click()"
            )

            page.wait_for_timeout(1200)

            if check_font():

                print("🔥 SUCCESS — JS ACTION")
                input("Press Enter...")
                context.close()
                exit()

            # --------------------------------------------------
            # Reopen
            # --------------------------------------------------

            open_font_menu()

            # --------------------------------------------------
            # Layer 2: parent
            # --------------------------------------------------

            print("\nJS CLICK — PARENT")

            parent = action.locator(
                ":scope > .jO7h3c"
            )

            if parent.count() > 0:

                parent.first.evaluate(
                    "(e) => e.click()"
                )

                page.wait_for_timeout(1200)

                if check_font():

                    print("🔥 SUCCESS — JS PARENT")
                    input("Press Enter...")
                    context.close()
                    exit()

            # --------------------------------------------------
            # Reopen
            # --------------------------------------------------

            open_font_menu()

            # --------------------------------------------------
            # Layer 3: text
            # --------------------------------------------------

            print("\nJS CLICK — TEXT")

            text = action.locator(
                ":scope .CNa0Bc"
            )

            if text.count() > 0:

                text.first.evaluate(
                    "(e) => e.click()"
                )

                page.wait_for_timeout(1200)

                if check_font():

                    print("🔥 SUCCESS — JS TEXT")
                    input("Press Enter...")
                    context.close()
                    exit()

    # ==========================================================
    # ATTEMPT 7
    # DISPATCH MOUSE EVENTS
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ATTEMPT 7 — DISPATCH MOUSE EVENTS")
    print("=" * 70)

    if open_font_menu():

        lexend = page.locator(
            '[data-action-id="docs-font-family-polymorphic-Lexend--Menu"]'
        )

        if lexend.count() > 0:

            text = lexend.locator(
                ".CNa0Bc"
            )

            if text.count() > 0:

                print(
                    "Dispatching mousedown → mouseup → click"
                )

                text.first.evaluate("""
                    (e) => {

                        const events = [
                            "mousedown",
                            "mouseup",
                            "click"
                        ];

                        for (const type of events) {

                            e.dispatchEvent(
                                new MouseEvent(
                                    type,
                                    {
                                        bubbles: true,
                                        cancelable: true,
                                        view: window
                                    }
                                )
                            );

                        }
                    }
                """)

                page.wait_for_timeout(1500)

                if check_font():

                    print(
                        "🔥🔥 SUCCESS — DISPATCH EVENTS"
                    )

                    input("Press Enter...")
                    context.close()
                    exit()

    # ==========================================================
    # ATTEMPT 8
    # KEYBOARD NAVIGATION
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ATTEMPT 8 — KEYBOARD NAVIGATION")
    print("=" * 70)

    if open_font_menu():

        print(
            "Trying ArrowDown instead of Down..."
        )

        # Important:
        # Playwright key is ArrowDown, NOT Down

        for i in range(11):

            page.keyboard.press(
                "ArrowDown"
            )

            page.wait_for_timeout(100)

        page.keyboard.press(
            "Enter"
        )

        print(
            "✓ Keyboard navigation executed"
        )

        page.wait_for_timeout(1500)

        if check_font():

            print(
                "🔥🔥 SUCCESS — KEYBOARD NAVIGATION"
            )

            input("Press Enter...")
            context.close()
            exit()

    # ==========================================================
    # FINAL DIAGNOSTICS
    # ==========================================================

    print("\n")
    print("=" * 70)
    print("ALL ATTEMPTS FAILED")
    print("=" * 70)

    print("\nFinal editor HTML:")

    print(
        editor.first.evaluate(
            "(el) => el.outerHTML"
        )
    )

    print("\nCurrent selection:")

    print(
        page.evaluate("""
            () => ({
                text: window.getSelection().toString(),
                rangeCount: window.getSelection().rangeCount
            })
        """)
    )

    print("\nCurrent URL:")
    print(page.url)

    print(
        "\n❌ Lexend was not applied by any tested method."
    )

    input("\nPress Enter to close...")

    context.close()