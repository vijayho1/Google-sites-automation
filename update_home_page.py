"""
Updates the default 'Home' page in Google Sites to have:
  - No stacked old sections/tables/rows
  - No extra header banner (deletes header if available, else Title only)
  - ONE single embed containing embeds/embed_home.html
Also removes the redundant 'Portfolio Home' page (and duplicate old 'Skills' page if found).
"""

import os
import sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from renderer.builder import open_google_sites, wait
from renderer.pages import open_pages_tab, navigate_to_page, find_page_treeitem, delete_page
from renderer.header import set_header_type
from renderer.embeds import insert_embed_code, get_newest_embed

SITE_URL = "https://sites.google.com/d/14Ed-__WVYV0k5ihi3HdDE1n0tUxCJljH/p/1Onn-nfBc-AfSBfNvGS7nLQfHdpZGxO2w/edit"
ROOT = os.path.dirname(os.path.abspath(__file__))
HOME_EMBED_PATH = os.path.join(ROOT, "embeds", "embed_home.html")
BROWSER_DATA_DIR = os.path.join(ROOT, "browser-data")


def clear_all_home_sections(page):
    """Delete all body content sections on the active page (excluding header and footer)."""
    print("Clearing old sections on Home...")
    for attempt in range(15):
        # Find sections inside main canvas
        sections = page.locator("section.yaqOZd:visible")
        cnt = sections.count()
        if cnt == 0:
            print(f"  No more sections found after {attempt} deletion(s).")
            break

        # Skip header section (class contains 'cJgDec' or first section with title textbox) and footer ('oKdM2c' / footer)
        deleted_one = False
        for idx in range(cnt - 1, -1, -1):
            sec = sections.nth(idx)
            # Check if it's the footer or header
            is_hdr_or_ftr = sec.evaluate("""(el) => {
                if (el.closest('footer')) return true;
                if (el.id && el.id.toLowerCase().includes('h.')) {
                    if (el.querySelector('[aria-label="Header type"], [aria-label="Delete header"]')) return true;
                }
                const cls = el.className || '';
                if (cls.includes('O13XJf') || cls.includes('mSMaIe')) return true; // header banner class
                if (el.querySelector('[aria-label="Header type"], [aria-label="Delete header"], [aria-label="Edit footer"], [aria-label="Hide footer on this page"]')) return true;
                return false;
            }""")
            if is_hdr_or_ftr:
                continue

            try:
                sec.scroll_into_view_if_needed(timeout=2000)
                sec.hover(force=True)
                wait(page, 300)
                del_btn = sec.locator('[aria-label="Delete section"]:visible, [aria-label="Delete"]:visible').first
                if del_btn.count() > 0 and del_btn.is_visible():
                    del_btn.click(force=True)
                    wait(page, 500)
                    print(f"  ✅ Deleted section #{idx + 1}")
                    deleted_one = True
                    break
            except Exception as e:
                print(f"  (Section #{idx + 1} notice: {e})")
        if not deleted_one:
            print("  No more deletable body sections found.")
            break


def delete_header_if_possible(page):
    """Try deleting the Google Sites header banner on Home for a seamless top-to-bottom embed."""
    try:
        hdr = page.locator("section.O13XJf:visible, section.mSMaIe:visible, section.yaqOZd:visible").first
        if hdr.count() > 0:
            hdr.hover(force=True)
            wait(page, 400)
            del_hdr = page.locator('[aria-label="Delete header"]:visible, [role="button"][aria-label*="Delete header" i]:visible').first
            if del_hdr.count() > 0 and del_hdr.is_visible():
                del_hdr.click(force=True)
                wait(page, 600)
                print("✅ Deleted header banner on Home")
                return True
    except Exception as e:
        print(f"  (Delete header notice: {e})")
    try:
        set_header_type(page, "title_only")
        print("ℹ️ Header set to Title only")
    except Exception:
        pass
    return False


def stretch_embed_full_height(page, embed_loc, target_h=1200):
    """Drag the bottom edge of the embed tile DOWN so the Home content shows generously."""
    try:
        embed_loc.scroll_into_view_if_needed(timeout=3000)
        embed_loc.click(force=True)
        wait(page, 400)
        box = embed_loc.bounding_box()
        if not box:
            return
        sx = box["x"] + box["width"] / 2
        sy = box["y"] + box["height"] - 4
        ty = min(box["y"] + target_h, 880)  # stay inside viewport during drag; we can do two passes!
        if box["height"] < target_h:
            print(f"Stretching embed height from {round(box['height'])}px toward {target_h}px...")
            # Drag down once cleanly to viewport bottom
            page.mouse.move(sx, sy)
            wait(page, 100)
            page.mouse.down()
            for s in range(1, 16):
                page.mouse.move(sx, sy + (ty - sy) * (s / 15))
                wait(page, 25)
            page.mouse.up()
            wait(page, 600)
            # Scroll down & do a second pass if possible
            page.mouse.wheel(0, 500)
            wait(page, 400)
            box2 = embed_loc.bounding_box()
            if box2 and box2["height"] < target_h:
                sx2 = box2["x"] + box2["width"] / 2
                sy2 = box2["y"] + box2["height"] - 4
                extra = min(target_h - box2["height"], 380)
                page.mouse.move(sx2, sy2)
                wait(page, 100)
                page.mouse.down()
                for s in range(1, 16):
                    page.mouse.move(sx2, sy2 + extra * (s / 15))
                    wait(page, 25)
                page.mouse.up()
                wait(page, 600)
            nb = embed_loc.bounding_box()
            if nb:
                print(f"  Embed height is now {round(nb['height'])}px")
    except Exception as e:
        print(f"  (Stretch notice: {e})")


def main():
    home_html = open(HOME_EMBED_PATH, "r", encoding="utf-8").read()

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

            # Switch to the default Home page
            navigate_to_page(page, "Home")
            wait(page, 1000)

            # Clear old sections & header on Home
            clear_all_home_sections(page)
            delete_header_if_possible(page)

            # Insert single clean embed_home.html
            embed = insert_embed_code(page, home_html, target_height=None)
            stretch_embed_full_height(page, embed, target_h=1150)

            # Remove redundant 'Portfolio Home' page
            if find_page_treeitem(page, "Portfolio Home"):
                print("Removing redundant 'Portfolio Home' page...")
                try:
                    delete_page(page, "Portfolio Home")
                except Exception as e:
                    print(f"  (Portfolio Home delete notice: {e})")

            # Remove duplicate old 'Skills' page (first occurrence if 2 exist)
            open_pages_tab(page)
            skills_items = page.locator('[role="treeitem"]:has(input[aria-label="Page title"][value="Skills"])')
            if skills_items.count() > 1:
                print(f"Found {skills_items.count()} 'Skills' pages — removing old first one...")
                try:
                    first_s = skills_items.first
                    first_s.hover()
                    wait(page, 300)
                    first_s.locator('[aria-label="Page actions"]').first.click()
                    wait(page, 400)
                    page.locator('[role="menuitem"][aria-label="Delete"], [role="menuitem"]:has-text("Delete")').first.click()
                    wait(page, 1000)
                    # Handle optional confirm modal
                    confirm = page.locator('div[role="button"]:has-text("Delete"):visible, button:has-text("Delete"):visible').last
                    if confirm.count() > 0 and confirm.is_visible():
                        confirm.click()
                        wait(page, 800)
                    print("✅ Removed duplicate old 'Skills' page")
                except Exception as e:
                    print(f"  (Duplicate Skills cleanup notice: {e})")

            print("\n" + "=" * 75)
            print("🎉 HOME PAGE UPDATED!")
            print("=" * 75)
            try:
                input("\n👉 Review your updated Home page in the browser, then press Enter to close...")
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
