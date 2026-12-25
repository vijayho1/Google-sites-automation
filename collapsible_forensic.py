from playwright.sync_api import sync_playwright
import time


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

def main():

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled"
            ]
        )

        context = browser.new_context(
            viewport={
                "width": 1400,
                "height": 1000
            }
        )

        page = context.new_page()

        print("=" * 80)
        print("GOOGLE SITES COLLAPSIBLE FORENSIC TEST")
        print("=" * 80)

        print("\nOpening Google Sites...")

        page.goto(
            SITES_URL,
            wait_until="domcontentloaded",
            timeout=60000
        )

        time.sleep(5)

        print("\nGoogle Sites opened.")
        print(
            "Navigate to the editor containing your existing collapsible."
        )

        input(
            "\nPress ENTER when ready..."
        )

        # ======================================================
        # FIND GROUPS
        # ======================================================

        groups = page.locator(
            'div[jsname="JNdkSc"]'
        )

        print("\n")
        print("=" * 80)
        print("GROUP DISCOVERY")
        print("=" * 80)

        print(
            "GROUP ELEMENT COUNT:",
            groups.count()
        )

        visible_groups = []

        for i in range(groups.count()):

            g = groups.nth(i)

            try:

                if not g.is_visible():
                    continue

                visible_groups.append(g)

            except:
                pass

        print(
            "VISIBLE GROUPS:",
            len(visible_groups)
        )

        # ======================================================
        # INSPECT EVERY GROUP
        # ======================================================

        for i, group in enumerate(visible_groups):

            inspect_group_deep(
                group,
                i
            )

        # ======================================================
        # NOW CLICK ONE EXISTING COLLAPSIBLE GROUP
        # ======================================================

        print("\n")
        print("=" * 80)
        print("ACTIVATING EXISTING COLLAPSIBLE")
        print("=" * 80)

        if len(visible_groups) < 2:

            print(
                "❌ Need at least one existing collapsible group."
            )

            input(
                "\nPress ENTER to close..."
            )

            browser.close()
            return

        group = visible_groups[1]

        print(
            "\nUsing GROUP [1]"
        )

        print(
            "Before click:"
        )

        print(
            group.inner_text()
        )

        # Click the group itself.
        try:

            group.click(
                position={
                    "x": 20,
                    "y": 20
                },
                force=True,
                timeout=5000
            )

        except Exception as ex:

            print(
                "Normal click failed:",
                ex
            )

            group.evaluate(
                """
                el => {
                    el.dispatchEvent(
                        new MouseEvent('mousedown', {
                            bubbles: true,
                            cancelable: true,
                            view: window
                        })
                    );

                    el.dispatchEvent(
                        new MouseEvent('mouseup', {
                            bubbles: true,
                            cancelable: true,
                            view: window
                        })
                    );

                    el.dispatchEvent(
                        new MouseEvent('click', {
                            bubbles: true,
                            cancelable: true,
                            view: window
                        })
                    );
                }
                """
            )

        time.sleep(1)

        # ======================================================
        # INSPECT PAGE FOR COLLAPSIBLE TOOLBAR
        # ======================================================

        print("\n")
        print("=" * 80)
        print("SEARCHING PAGE FOR COLLAPSIBLE TOOLBAR")
        print("=" * 80)

        matches = page.get_by_text(
            "Collapsible",
            exact=True
        )

        print(
            "Collapsible matches:",
            matches.count()
        )

        for i in range(matches.count()):

            el = matches.nth(i)

            try:

                print("\nMATCH", i)

                print(
                    "visible:",
                    el.is_visible()
                )

                print(
                    "tag:",
                    el.evaluate(
                        "el => el.tagName"
                    )
                )

                print(
                    "class:",
                    el.get_attribute("class")
                )

                print(
                    "outerHTML:"
                )

                print(
                    el.evaluate(
                        "el => el.outerHTML"
                    )[:5000]
                )

            except Exception as ex:

                print(
                    "ERROR:",
                    ex
                )

        # ======================================================
        # DUMP POSSIBLE TOOLBAR
        # ======================================================

        print("\n")
        print("=" * 80)
        print("VISIBLE TOOLBAR-LIKE ELEMENTS")
        print("=" * 80)

        toolbar_candidates = page.locator(
            '[role="toolbar"]'
        )

        print(
            "ROLE=TOOLBAR COUNT:",
            toolbar_candidates.count()
        )

        for i in range(
            toolbar_candidates.count()
        ):

            t = toolbar_candidates.nth(i)

            try:

                if not t.is_visible():
                    continue

                print("\nTOOLBAR", i)

                print(
                    t.inner_text()
                )

                print(
                    t.evaluate(
                        "el => el.outerHTML"
                    )[:10000]
                )

            except:
                pass

        # ======================================================
        # SCREENSHOT
        # ======================================================

        page.screenshot(
            path="collapsible_toolbar_forensic.png",
            full_page=True
        )

        print("\n")
        print("=" * 80)
        print("FORENSIC TEST COMPLETE")
        print("=" * 80)

        print(
            "Screenshot:",
            "collapsible_toolbar_forensic.png"
        )

        input(
            "\nPress ENTER to close..."
        )

        browser.close()


if __name__ == "__main__":
    main()