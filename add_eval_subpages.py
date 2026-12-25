"""
Creates Full-page embed pages for Evaluation-1 through Evaluation-4 and nests
them as subpages under 'Assignments' in the Google Sites Pages sidebar.
"""

import os
import sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from renderer.builder import open_google_sites, wait
from renderer.pages import open_pages_tab, find_page_treeitem, get_all_pages, delete_page
from add_fullpage_embed import create_full_page_embed

SITE_URL = "https://sites.google.com/d/14Ed-__WVYV0k5ihi3HdDE1n0tUxCJljH/p/1Onn-nfBc-AfSBfNvGS7nLQfHdpZGxO2w/edit"
ROOT = os.path.dirname(os.path.abspath(__file__))
EMBEDS_DIR = os.path.join(ROOT, "embeds")
BROWSER_DATA_DIR = os.path.join(ROOT, "browser-data")


def nest_under_parent(page, child_name: str, parent_name: str) -> bool:
    open_pages_tab(page)
    wait(page, 400)
    child = find_page_treeitem(page, child_name)
    parent = find_page_treeitem(page, parent_name)
    if not child or not parent:
        print(f"  ⚠️ Could not find child='{child_name}' or parent='{parent_name}' for nesting")
        return False

    cbox = child.bounding_box()
    pbox = parent.bounding_box()
    if not cbox or not pbox:
        print(f"  ⚠️ Could not measure bounding boxes for '{child_name}' -> '{parent_name}'")
        return False

    sx = cbox["x"] + cbox["width"] * 0.45
    sy = cbox["y"] + cbox["height"] * 0.5
    tx = pbox["x"] + pbox["width"] * 0.5
    ty = pbox["y"] + pbox["height"] * 0.5  # drop directly ON center of parent to nest as subpage

    print(f"  👉 Dragging '{child_name}' onto '{parent_name}' ({round(sx)},{round(sy)} -> {round(tx)},{round(ty)})...")
    page.mouse.move(sx, sy)
    wait(page, 120)
    page.mouse.down()
    wait(page, 220)
    steps = 18
    for i in range(1, steps + 1):
        cx = sx + (tx - sx) * (i / steps)
        cy = sy + (ty - sy) * (i / steps)
        page.mouse.move(cx, cy)
        wait(page, 35)
    wait(page, 350)
    page.mouse.up()
    wait(page, 1200)
    return True


def main():
    evals = [
        ("Evaluation-1", os.path.join(EMBEDS_DIR, "embed_eval1.html")),
        ("Evaluation-2", os.path.join(EMBEDS_DIR, "embed_eval2.html")),
        ("Evaluation-3", os.path.join(EMBEDS_DIR, "embed_eval3.html")),
        ("Evaluation-4", os.path.join(EMBEDS_DIR, "embed_eval4.html")),
    ]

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

            # Create all 4 Full-page embeds
            for name, path in evals:
                if find_page_treeitem(page, name):
                    print(f"Deleting existing '{name}' before recreating...")
                    delete_page(page, name)
                    wait(page, 600)
                code = open(path, encoding="utf-8").read()
                create_full_page_embed(page, name, code)
                wait(page, 600)

            # Nest each Evaluation under 'Assignments'
            print("\n" + "-" * 60)
            print("NESTING SUBPAGES UNDER 'ASSIGNMENTS'")
            print("-" * 60)
            for name, _ in evals:
                nest_under_parent(page, name, "Assignments")

            print("\nFinal page hierarchy:")
            for p_info in get_all_pages(page):
                prefix = "  └─ " if p_info.get("is_subpage") else "• "
                print(f"{prefix}{p_info.get('name')} (parent={p_info.get('parent')})")

            print("\n" + "=" * 75)
            print("🎉 EVALUATION SUBPAGES COMPLETE!")
            print("=" * 75)
            try:
                input("\n👉 Review your subpages in the browser, then press Enter to close...")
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
