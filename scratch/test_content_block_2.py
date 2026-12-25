"""
Test script to diagnose and fix Content Block 2 right side image text writing.
"""

import os
import sys
from playwright.sync_api import sync_playwright

BROWSER_DATA_DIR = "browser-data"

def main():
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR,
            headless=False,
            viewport={"width": 1440, "height": 900},
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        page = context.pages[0] if context.pages else context.new_page()

        from renderer.builder import open_google_sites, dismiss_stray_popups
        open_google_sites(page)
        dismiss_stray_popups(page)

        from content_blocks import insert_layout_2

        sample_img = "collapsible_multi_success.png"
        print("\n--- Testing Content Block 2 with Left and Right items ---")
        items = [
            {
                "heading": "Left Column Title",
                "body": "Left column body text describing the first concept.",
                "image": sample_img if os.path.exists(sample_img) else None
            },
            {
                "heading": "Right Column Title",
                "body": "Right column body text describing the second concept.",
                "image": sample_img if os.path.exists(sample_img) else None
            }
        ]

        try:
            sec = insert_layout_2(page, items=items)
            print("✅ Content Block 2 finished successfully!")
        except Exception as e:
            print(f"❌ Error in Content Block 2: {e}")
            import traceback
            traceback.print_exc()

        # Check what text actually got written in the section
        text_boxes = page.locator('div[role="main"] section:last-of-type .j6NFV')
        print(f"\nFound {text_boxes.count()} text boxes in section:")
        for i in range(text_boxes.count()):
            print(f"  Box {i}: '{text_boxes.nth(i).inner_text().strip()}'")

        context.close()

if __name__ == "__main__":
    main()
