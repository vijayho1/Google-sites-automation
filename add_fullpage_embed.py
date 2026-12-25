"""
Add a Google Sites 'Full page embed' page containing pricetracker_single_embed.html.
Replaces the regular 'Price Tracker' page created in the previous step (if present)
so the navigation stays spotless with zero duplicate page titles.
"""

import os
import sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from renderer.builder import open_google_sites, wait
from renderer.pages import open_pages_tab, find_page_treeitem, delete_page

SITE_URL = "https://sites.google.com/d/14Ed-__WVYV0k5ihi3HdDE1n0tUxCJljH/p/1Onn-nfBc-AfSBfNvGS7nLQfHdpZGxO2w/edit"
PAGE_NAME = "Price Tracker"
EMBED_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pricetracker_single_embed.html")
BROWSER_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "browser-data")


def create_full_page_embed(page, page_name: str, html_code: str):
    open_pages_tab(page)
    wait(page, 500)

    # Hover the bottom '+' button to reveal speed-dial options
    new_btn = page.locator('[role="button"][aria-label="New page"]').first
    if not new_btn.is_visible():
        sd = page.locator("div.es0ex, div.ZT1L7d").first
        if sd.count() > 0:
            sd.hover()
            wait(page, 400)
    new_btn.hover()
    wait(page, 600)

    # Locate 'Full page embed' speed-dial option
    fpe_selectors = [
        '[role="button"][aria-label*="Full page embed" i]',
        '[role="menuitem"][aria-label*="Full page embed" i]',
        '[aria-label*="Full page embed" i]',
        'div[role="button"]:has-text("Full page embed")',
        'span:has-text("Full page embed")',
    ]
    fpe = None
    for sel in fpe_selectors:
        loc = page.locator(sel).first
        if loc.count() > 0 and loc.is_visible():
            fpe = loc
            print(f"Found Full page embed button via: {sel}")
            break

    if not fpe:
        # Log visible aria-labels near the bottom-right sidebar for quick diagnostics
        labels = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('[aria-label]'))
              .filter(el => el.offsetParent !== null)
              .map(el => el.getAttribute('aria-label'))
              .filter(l => /page|embed|link|menu|section|add/i.test(l));
        }""")
        print("Visible related aria-labels:", sorted(set(labels)))
        raise RuntimeError("Could not find 'Full page embed' option in Pages speed-dial.")

    fpe.click()
    wait(page, 800)

    # Name the page in the dialog
    name_input = page.locator('input[aria-label="Name"]').last
    name_input.wait_for(state="visible", timeout=5000)
    name_input.fill(page_name)
    wait(page, 300)

    done_btn = page.locator('div[role="button"]:has-text("Done"), button:has-text("Done")').last
    done_btn.click()
    wait(page, 2200)
    print(f"✅ Created Full page embed: '{page_name}'")

    # Click 'Add embed' button inside the newly created full-page embed canvas
    add_embed_selectors = [
        '[role="button"]:has-text("Add embed"):visible',
        'button:has-text("Add embed"):visible',
        '[aria-label*="Add embed" i]:visible',
        'div:has-text("Add embed"):visible',
    ]
    add_btn = None
    for sel in add_embed_selectors:
        loc = page.locator(sel).last
        if loc.count() > 0 and loc.is_visible():
            add_btn = loc
            print(f"Clicking Add embed via: {sel}")
            break

    if not add_btn:
        raise RuntimeError("Could not find 'Add embed' button on the Full page embed canvas.")

    add_btn.click()
    wait(page, 800)

    # Now inside the standard Embed dialog -> switch to 'Embed code' tab
    dialog = page.locator('[role="dialog"]').first
    dialog.wait_for(state="visible", timeout=6000)

    embed_code_tab = dialog.locator('[role="tab"]:has-text("Embed code"), [role="tab"][aria-label*="code" i]').first
    embed_code_tab.click()
    wait(page, 300)

    code_area = dialog.locator('textarea, [role="textbox"], div[contenteditable="true"]').first
    code_area.click()
    wait(page, 150)

    dialog.evaluate(
        """(dlg, code) => {
            const ta = dlg.querySelector('textarea');
            if (ta) {
                ta.value = code;
                ta.dispatchEvent(new Event('input', { bubbles: true }));
                ta.dispatchEvent(new Event('change', { bubbles: true }));
                return true;
            }
            const ed = dlg.querySelector('[contenteditable="true"], [role="textbox"]');
            if (ed) {
                ed.innerText = code;
                ed.dispatchEvent(new Event('input', { bubbles: true }));
                return true;
            }
            return false;
        }""",
        html_code,
    )
    wait(page, 400)

    next_btn = dialog.locator('[role="button"]:has-text("Next"):visible, button:has-text("Next"):visible').last
    next_btn.click()
    wait(page, 1200)

    insert_btn = dialog.locator('[role="button"]:has-text("Insert"):visible, button:has-text("Insert"):visible').last
    insert_btn.click()
    try:
        dialog.wait_for(state="hidden", timeout=5000)
    except Exception:
        page.keyboard.press("Enter")
    wait(page, 1500)
    print(f"✅ Full page embed HTML inserted ({len(html_code)} chars)!")


def main():
    with open(EMBED_FILE, "r", encoding="utf-8") as f:
        html_code = f.read()

    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            BROWSER_DATA_DIR,
            headless=False,
            viewport={"width": 1440, "height": 900},
            args=["--no-first-run", "--no-default-browser-check"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            open_google_sites(page, timeout=60, site_url=SITE_URL)

            # Remove previous regular 'Price Tracker' page if it exists
            if find_page_treeitem(page, PAGE_NAME):
                print(f"Removing previous regular '{PAGE_NAME}' page first...")
                delete_page(page, PAGE_NAME)
                wait(page, 800)

            create_full_page_embed(page, PAGE_NAME, html_code)

            print("\n" + "=" * 75)
            print("🎉 FULL PAGE EMBED COMPLETE!")
            print("=" * 75)
            try:
                input("\n👉 Review your Full-page embed in the browser, then press Enter to close...")
            except (KeyboardInterrupt, EOFError):
                pass
        finally:
            try:
                ctx.close()
            except Exception:
                pass
            print("✅ Finished.")


if __name__ == "__main__":
    main()
