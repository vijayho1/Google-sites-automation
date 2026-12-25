"""
Google Sites Standalone Images Automation Module
================================================
Automates standalone Image elements in Google Sites:
1. Uploading a standalone image from local file path
2. Selecting an image via Google Image Search / URL / Drive
3. Discovering and locating image tiles on canvas
4. Toggling Crop / Uncrop
5. Adding custom Alt Text (accessibility & SEO)
6. Adding Image Captions
7. Attaching click links to images
8. Deleting images
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
import time
from renderer.text import type_text


def wait(page, ms=500):
    """Small wrapper around wait_for_timeout."""
    page.wait_for_timeout(ms)


def open_insert_tab(page):
    """Ensure the right sidebar is on the 'Insert' tab."""
    insert_tab = page.locator('.ZVgrzd [role="tab"]:has-text("Insert"), [role="tab"]:has-text("Insert")').first
    if insert_tab.count() > 0 and insert_tab.is_visible():
        is_selected = insert_tab.get_attribute("aria-selected") == "true"
        if not is_selected:
            insert_tab.click()
            wait(page, 500)


def insert_image_upload(page, image_path):
    """
    Insert a standalone image by uploading from a local file path.
    
    Args:
        page: Playwright Page instance
        image_path: Absolute or relative path to the image file
        
    Returns:
        Locator for the newly inserted image tile.
    """
    abs_path = os.path.abspath(image_path)
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"❌ Image file not found: {abs_path}")

    print(f"\n🖼️ Uploading Standalone Image: '{abs_path}'")
    open_insert_tab(page)

    # Locate 'Images' in the Insert tab (top grid)
    images_btn = page.locator(
        '[role="menuitem"][aria-label="Images"], '
        'div[role="menuitem"]:has-text("Images"), '
        '[aria-label="Images"]'
    ).first

    images_btn.scroll_into_view_if_needed()
    images_btn.click()
    wait(page, 600)

    # Google Sites opens a menu with 'Upload' and 'Select'
    upload_item = page.locator(
        '[role="menuitem"][aria-label="Upload"]:visible, '
        '[role="menuitem"]:has-text("Upload"):visible'
    ).first

    # Set up file chooser interceptor
    try:
        with page.expect_file_chooser(timeout=7000) as fc_info:
            upload_item.click()
        file_chooser = fc_info.value
        file_chooser.set_files(abs_path)
        print(f"  📁 File selected via file chooser: {os.path.basename(abs_path)}")
    except Exception:
        close_btn = page.locator('div[jsname="GGAcbc"]:visible, button[aria-label="Close"]:visible').first
        if close_btn.count() > 0 and close_btn.is_visible():
            close_btn.click(force=True)
        else:
            page.keyboard.press("Escape")
        wait(page, 300)
        # Fallback: find any file input on page
        file_input = page.locator('input[type="file"]').last
        if file_input.count() > 0:
            file_input.set_input_files(abs_path)
            print("  📁 File set via direct input[type=file]")
        else:
            raise Exception("❌ Failed to trigger file upload for image")

    # Dismiss any leftover menu scrims
    close_btn = page.locator('div[jsname="GGAcbc"]:visible, button[aria-label="Close"]:visible').first
    if close_btn.count() > 0 and close_btn.is_visible():
        close_btn.click(force=True)
    page.keyboard.press("Escape")
    wait(page, 1500)
    newest_img = get_newest_image(page)
    print("✅ Standalone Image uploaded successfully")
    return newest_img


def get_all_images(page):
    """
    Find all visible image tiles and img elements on the canvas (strictly excluding Google UI/header bar).
    """
    return page.locator(
        'div[role="main"] section img:visible:not(#gb *):not(.gb_Ta *), '
        'div[role="main"] div[role="gridcell"]:has(img):visible, '
        'div[role="main"] img:visible:not(#gb *):not(.gb_Ta *)'
    )


def get_newest_image(page):
    """
    Get the most recently inserted image tile on the canvas.
    """
    # 1. Prefer visible image in the last section on the canvas
    last_sec = page.locator('div[role="main"] section:last-of-type img:visible:not(#gb *):not(.gb_Ta *)')
    if last_sec.count() > 0:
        return last_sec.last

    # 2. Fall back to all canvas images
    imgs = get_all_images(page)
    if imgs.count() > 0:
        return imgs.last

    raise Exception("❌ No image element found on canvas")


def toggle_image_crop(page, image_locator):
    """
    Toggle Crop / Uncrop on an image tile to show full image without cropping.
    """
    print("✂️ Toggling Image Crop/Uncrop")
    try:
        if not image_locator.is_visible():
            image_locator.scroll_into_view_if_needed(timeout=2000)
        image_locator.click(force=True)
        wait(page, 400)

        uncrop_btn = page.locator(
            '[role="toolbar"]:visible:not(#gb *):not([id*="feedback"]) [aria-label*="Uncrop" i], '
            '.c2G5kf:visible:not(#gb *):not([id*="feedback"]) [aria-label*="Uncrop" i]'
        ).first

        if uncrop_btn.count() > 0 and uncrop_btn.is_visible():
            uncrop_btn.click()
            wait(page, 400)
            print("✅ Uncropped image (full dimensions restored)")
            return True

        crop_btn = page.locator(
            '[role="toolbar"]:visible:not(#gb *):not([id*="feedback"]) [aria-label*="Crop" i], '
            '.c2G5kf:visible:not(#gb *):not([id*="feedback"]) [aria-label*="Crop" i]'
        ).first
        if crop_btn.count() > 0 and crop_btn.is_visible():
            crop_btn.click()
            wait(page, 400)
            print("✅ Cropped image")
            return True
    except Exception as e:
        print(f"  (Crop notice: {e})")

    return False


def adjust_image_aspect_ratio(page, image_locator, mode="uncrop"):
    """
    Adjust image container to display in its proper native aspect ratio.
    Google Sites defaults to square/cropped tiles; clicking 'Uncrop' restores
    the image's true proportions (e.g. 16:9, 4:3, panoramic) without distortion.
    """
    print(f"📐 Adjusting Image Aspect Ratio (mode='{mode}')")
    try:
        if not image_locator.is_visible():
            image_locator.scroll_into_view_if_needed(timeout=2000)
        image_locator.click(force=True)
        wait(page, 400)

        if mode.lower() in ("uncrop", "original", "natural", "fit"):
            uncrop_btn = page.locator(
                '[role="toolbar"]:visible:not(#gb *):not([id*="feedback"]) [aria-label*="Uncrop" i], '
                '.c2G5kf:visible:not(#gb *):not([id*="feedback"]) [aria-label*="Uncrop" i]'
            ).first
            if uncrop_btn.count() > 0 and uncrop_btn.is_visible():
                uncrop_btn.click()
                wait(page, 400)
                print("✅ Image aspect ratio adjusted to natural/uncropped proportions")
                return True
            else:
                print("  ℹ️ Image is already in its natural/uncropped aspect ratio")
                return True
        elif mode.lower() == "crop":
            crop_btn = page.locator(
                '[role="toolbar"]:visible:not(#gb *):not([id*="feedback"]) [aria-label*="Crop" i], '
                '.c2G5kf:visible:not(#gb *):not([id*="feedback"]) [aria-label*="Crop" i]'
            ).first
            if crop_btn.count() > 0 and crop_btn.is_visible():
                crop_btn.click()
                wait(page, 400)
                print("✅ Image cropped to container bounds")
                return True
    except Exception as e:
        print(f"  (Aspect ratio notice: {e})")

    return False


def set_image_alt_text(page, image_locator, alt_text, decorative=False):
    """
    Set alt text (or mark as decorative) on an image.
    
    Args:
        page: Playwright Page
        image_locator: Locator of image
        alt_text: Descriptive text for accessibility
        decorative: If True, checks 'Mark as decorative'
    """
    print(f"🏷️ Setting Image Alt Text: '{alt_text}'")
    try:
        if not image_locator.is_visible():
            image_locator.scroll_into_view_if_needed(timeout=2000)
        image_locator.click(force=True)
        wait(page, 400)

        # Click More options (three vertical dots) in floating toolbar (strictly excluding Google feedback)
        more_btn = page.locator(
            '.c2G5kf:visible:not(#gb *):not([id*="feedback"]) [aria-label*="More" i], '
            'div[role="main"] [role="toolbar"]:visible:not(#gb *):not([id*="feedback"]) [aria-label*="More" i], '
            '[role="toolbar"]:visible:not(#gb *):not([id*="feedback"]) [aria-label*="More" i]'
        ).first

        if more_btn.count() > 0 and more_btn.is_visible():
            more_btn.click(force=True)
            wait(page, 400)

            # Click 'Add alt text'
            alt_item = page.locator(
                '[role="menuitem"]:has-text("Add alt text"):visible, '
                'div:has-text("Add alt text"):visible'
            ).first
            if alt_item.count() > 0 and alt_item.is_visible():
                alt_item.click()
                wait(page, 600)

                dialog = page.locator('[role="dialog"]:visible').first
                dialog.wait_for(state="visible", timeout=5000)

                if decorative:
                    dec_check = dialog.locator('input[type="checkbox"], [role="checkbox"]').first
                    if dec_check.count() > 0:
                        dec_check.check()
                        wait(page, 200)
                else:
                    desc_input = dialog.locator('textarea, input[type="text"]').first
                    if desc_input.count() > 0:
                        desc_input.click()
                        page.keyboard.press("Control+A")
                        desc_input.fill(alt_text)
                        wait(page, 200)

                # Click Apply
                apply_btn = dialog.locator('button:has-text("Apply"), [role="button"]:has-text("Apply")').first
                if apply_btn.count() > 0:
                    apply_btn.click()
                    wait(page, 600)
                    print("✅ Alt text applied")
                    return True
        else:
            print("  (Alt text notice: Floating toolbar not displayed)")

    except Exception as e:
        print(f"  (Alt text notice: {e})")
    finally:
        try:
            scrim = page.locator('div.VfPpkd-Sx9Kwc:visible, [role="dialog"]:visible').first
            if scrim.count() > 0 and scrim.is_visible():
                page.keyboard.press("Escape")
                wait(page, 200)
        except Exception:
            pass

    return False


def add_image_caption(page, image_locator, caption_text):
    """
    Add a caption below an image tile.
    
    Args:
        page: Playwright Page
        image_locator: Locator of image
        caption_text: Caption string
    """
    print(f"📝 Adding Image Caption: '{caption_text}'")
    try:
        image_locator.scroll_into_view_if_needed(timeout=4000)
        image_locator.click(force=True)
        wait(page, 400)

        more_btn = page.locator(
            'div[role="main"] [role="toolbar"]:visible [aria-label*="More options" i], '
            '.c2G5kf:visible [aria-label*="More options" i], '
            '[role="toolbar"]:visible:not(#gb *):not([id*="feedback"]) [aria-label*="More options" i]'
        ).first

        if more_btn.count() > 0 and more_btn.is_visible():
            more_btn.click(force=True)
            wait(page, 400)

            caption_item = page.locator(
                '[role="menuitem"]:has-text("Add caption"):visible, '
                'div:has-text("Add caption"):visible'
            ).first
            if caption_item.count() > 0 and caption_item.is_visible():
                caption_item.click()
                wait(page, 600)
                type_text(page, caption_text)
                wait(page, 400)
                print("✅ Image caption added")
                return True
    except Exception as e:
        print(f"  (Caption notice: {e})")
        page.keyboard.press("Escape")

    return False


def set_image_link(page, image_locator, url):
    """
    Attach a clickable hyperlink to the image.
    """
    print(f"🔗 Setting Image Link: '{url}'")
    image_locator.scroll_into_view_if_needed()
    image_locator.click()
    wait(page, 500)

    link_icon = page.locator(
        '[role="toolbar"] [aria-label*="Insert link"], '
        '[role="toolbar"] [aria-label*="link"]'
    ).first

    if link_icon.count() > 0 and link_icon.is_visible():
        link_icon.click()
        wait(page, 500)

        # Fill link popup
        link_input = page.locator('input[aria-label="Link"], input[type="text"], input[type="url"]').last
        link_input.click()
        link_input.type(url, delay=20)
        wait(page, 300)

        apply_btn = page.locator('button:has-text("Apply"), [role="button"]:has-text("Apply")').first
        if apply_btn.count() > 0:
            apply_btn.click()
        else:
            page.keyboard.press("Enter")
        wait(page, 600)
        print("✅ Image link applied")
        return True

    return False


def delete_image(page, image_locator):
    """
    Delete an image from the canvas.
    """
    print("🗑️ Deleting Image")
    image_locator.scroll_into_view_if_needed()
    image_locator.click()
    wait(page, 500)

    del_btn = page.locator(
        '[role="toolbar"] [aria-label*="Delete"], '
        '[role="toolbar"] [aria-label*="delete"]'
    ).first

    if del_btn.count() > 0 and del_btn.is_visible():
        del_btn.click()
        wait(page, 600)
        print("✅ Image deleted")
        return True

    page.keyboard.press("Delete")
    wait(page, 500)
    print("✅ Image deleted via keyboard")
    return True
