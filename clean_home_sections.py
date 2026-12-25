"""
Surgically cleans the default 'Home' page:
  - Keeps ONLY the header (minimized to Title only / deleted) and the single
    new Home embed section (the section with an iframe taller than 500px).
  - Deletes every other old section (old TOC, old buttons, old text, old image).
  - If the new Home embed was somehow removed, re-inserts embeds/embed_home.html cleanly.
"""
import os
import sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renderer.builder import open_google_sites, wait
from renderer.pages import navigate_to_page
from renderer.sections import get_all_sections
from renderer.embeds import insert_embed_code
from update_home_page import stretch_embed_full_height

SITE_URL = "https://sites.google.com/d/14Ed-__WVYV0k5ihi3HdDE1n0tUxCJljH/p/1Onn-nfBc-AfSBfNvGS7nLQfHdpZGxO2w/edit"
ROOT = os.path.dirname(os.path.abspath(__file__))
HOME_EMBED_PATH = os.path.join(ROOT, "embeds", "embed_home.html")
BROWSER_DATA_DIR = os.path.join(ROOT, "browser-data")


def main():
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
            navigate_to_page(page, "Home")
            wait(page, 1200)

            for step in range(20):
                sections = get_all_sections(page)
                info = sections.evaluate_all("""(els) => els.map((el, i) => {
                    const txt = (el.innerText || '').trim().slice(0, 60).replace(/\\n+/g, ' | ');
                    const isHdr = !!el.querySelector('[aria-label="Delete header"], [aria-label="Header type"]');
                    const isFtr = !!el.closest('footer') || !!el.querySelector('[aria-label="Edit footer"], [aria-label="Hide footer on this page"]');
                    const isVis = el.offsetParent !== null && el.getBoundingClientRect().height > 10;
                    const iframes = el.querySelectorAll('iframe').length;
                    const h = Math.round(el.getBoundingClientRect().height);
                    return { i, txt, isHdr, isFtr, isVis, iframes, h };
                })""")
                # Identify sections to delete: visible, not header, not footer, and NOT our tall Home embed (iframes >= 1 && h >= 500)
                old = [s for s in info if s["isVis"] and not s["isHdr"] and not s["isFtr"] and not (s["iframes"] >= 1 and s["h"] >= 500)]
                keepers = [s for s in info if s["isVis"] and s["iframes"] >= 1 and s["h"] >= 500]
                print(f"[Pass {step}] keep_embed={len(keepers)} | old_to_delete={len(old)}")
                if not old:
                    break

                target_idx = old[0]["i"]
                target_sec = sections.nth(target_idx)
                target_sec.scroll_into_view_if_needed(timeout=3000)
                wait(page, 200)
                box = target_sec.bounding_box()
                if box:
                    page.mouse.move(box["x"] + 24, box["y"] + 24)
                    wait(page, 350)
                del_btn = page.locator('[aria-label="Delete section"]:visible').first
                if del_btn.count() == 0 or not del_btn.is_visible():
                    del_btn = target_sec.locator('[aria-label*="Delete" i]:visible').first
                if del_btn.count() > 0 and del_btn.is_visible():
                    del_btn.click(force=True)
                    wait(page, 600)
                    print(f"   ✅ Deleted old section i={target_idx} ({old[0]['txt']})")
                else:
                    print(f"   ⚠️ Could not click Delete on i={target_idx}; stopping.")
                    break

            # Verify tall Home embed exists; if not, insert it fresh now!
            sections = get_all_sections(page)
            has_embed = sections.evaluate_all("""(els) => els.some(el => el.offsetParent !== null && el.querySelectorAll('iframe').length >= 1 && el.getBoundingClientRect().height >= 500)""")
            if not has_embed:
                print("Inserting fresh embeds/embed_home.html on Home...")
                home_html = open(HOME_EMBED_PATH, encoding="utf-8").read()
                emb = insert_embed_code(page, home_html, target_height=None)
                stretch_embed_full_height(page, emb, target_h=1150)

            page.evaluate("window.scrollTo(0, 0)")
            wait(page, 400)
            # Final summary of remaining visible sections
            final_info = get_all_sections(page).evaluate_all("""(els) => els.filter(el => el.offsetParent !== null && el.getBoundingClientRect().height > 10).map(el => ({
                h: Math.round(el.getBoundingClientRect().height),
                iframes: el.querySelectorAll('iframe').length,
                isHdr: !!el.querySelector('[aria-label="Delete header"], [aria-label="Header type"]'),
                isFtr: !!el.closest('footer') || !!el.querySelector('[aria-label="Edit footer"]'),
                txt: (el.innerText || '').trim().slice(0, 50).replace(/\\n+/g, ' | ')
            }))""")
            print("\nRemaining visible sections on Home:")
            for s in final_info:
                print(f"   h={s['h']:4d} iframes={s['iframes']} hdr={s['isHdr']} ftr={s['isFtr']} txt={s['txt']!r}")

            print("\n" + "=" * 75)
            print("🎉 HOME PAGE IS NOW SPOTLESS!")
            print("=" * 75)
            try:
                input("\n👉 Review Home in the browser, then press Enter to close...")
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
