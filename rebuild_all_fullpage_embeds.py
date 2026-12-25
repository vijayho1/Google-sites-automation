"""
Replaces the regular Google Sites pages with clean Full-page embed pages:
  - Home (via Portfolio Home -> Make home page -> delete old Home -> rename to Home)
  - Learnings
  - Assignments (unified 5-tab hub: Overview + Evaluation-1..4)
  - Skills
Keeps the existing 'Price Tracker' Full-page embed page untouched.
"""

import os
import sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from renderer.builder import open_google_sites, wait
from renderer.pages import open_pages_tab, find_page_treeitem, delete_page, rename_page
from add_fullpage_embed import create_full_page_embed

SITE_URL = "https://sites.google.com/d/14Ed-__WVYV0k5ihi3HdDE1n0tUxCJljH/p/1Onn-nfBc-AfSBfNvGS7nLQfHdpZGxO2w/edit"
ROOT = os.path.dirname(os.path.abspath(__file__))
EMBEDS_DIR = os.path.join(ROOT, "embeds")
BROWSER_DATA_DIR = os.path.join(ROOT, "browser-data")


def try_make_home_page(page, page_name: str) -> bool:
    open_pages_tab(page)
    item = find_page_treeitem(page, page_name)
    if not item:
        return False
    item.hover()
    wait(page, 300)
    item.locator('[aria-label="Page actions"]').first.click()
    wait(page, 500)
    mh = page.locator(
        '[role="menuitem"][aria-label*="Make home page" i], '
        '[role="menuitem"]:has-text("Make home page")'
    ).first
    if mh.count() > 0 and mh.is_visible():
        mh.click()
        wait(page, 1200)
        print(f"✅ Set '{page_name}' as home page")
        return True
    print(f"ℹ️ 'Make home page' option not available for '{page_name}'")
    page.keyboard.press("Escape")
    wait(page, 300)
    return False


def main():
    pages_to_create = [
        ("Learnings", os.path.join(EMBEDS_DIR, "embed_learnings.html")),
        ("Assignments", os.path.join(EMBEDS_DIR, "embed_assignments.html")),
        ("Skills", os.path.join(EMBEDS_DIR, "embed_skills.html")),
    ]
    old_pages_to_remove = ["Learnings", "Assignments", "Skills", "Openended-Project"]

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

            # 1. Remove old multi-section pages so nav has zero duplicates
            for old_name in old_pages_to_remove:
                if find_page_treeitem(page, old_name):
                    print(f"Deleting old regular page: '{old_name}'...")
                    try:
                        delete_page(page, old_name)
                    except Exception as e:
                        print(f"  (Delete notice for '{old_name}': {e})")
                    wait(page, 700)

            # 2. Replace Home with a Full-page embed if Google Sites allows Make home page
            home_html = open(os.path.join(EMBEDS_DIR, "embed_home.html"), encoding="utf-8").read()
            if find_page_treeitem(page, "Portfolio Home"):
                delete_page(page, "Portfolio Home")
                wait(page, 600)
            create_full_page_embed(page, "Portfolio Home", home_html)
            if try_make_home_page(page, "Portfolio Home"):
                if find_page_treeitem(page, "Home"):
                    try:
                        delete_page(page, "Home")
                        wait(page, 600)
                    except Exception as e:
                        print(f"  (Could not delete old Home: {e})")
                try:
                    rename_page(page, "Portfolio Home", "Home")
                except Exception as e:
                    print(f"  (Could not rename Portfolio Home -> Home: {e})")

            # 3. Create Full-page embed pages for Learnings, Assignments, Skills
            for pname, fpath in pages_to_create:
                code = open(fpath, encoding="utf-8").read()
                create_full_page_embed(page, pname, code)
                wait(page, 700)

            print("\n" + "=" * 75)
            print("🎉 ALL FULL-PAGE EMBED PAGES COMPLETE!")
            print("=" * 75)
            try:
                input("\n👉 Review all Full-page embeds in the browser, then press Enter to close...")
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
