# Google Sites Images Research Notes

## 1. Overview
Standalone images are inserted directly from the Insert tab and differ from placeholder images inside Content Blocks.

## 2. Controls & Selectors
- **Insert Menu Selector**:
  ```css
  [role="menuitem"][aria-label="Images"]
  ```
  - Submenu options:
    - **Upload**: Triggers native file chooser.
    - **Select**: Google Drive / Google Search modal.
- **Canvas Image Toolbar**:
  - **Crop / Uncrop**: Toggles between 1:1 fitting and original aspect ratio.
  - **Insert Link**: Attaches clickable hyperlink.
  - **More Options**:
    - **Add Alt Text**: Opens modal dialog for descriptive text (SEO and accessibility) or marking decorative.
    - **Add Caption**: Inserts caption textbox beneath image.
    - **Replace Image**: Allows swapping image.
  - **Delete**: Removes image.

## 3. Automation Module
Implemented in [`renderer/images.py`](file:///home/vijay/Projects/google-sites-automation/renderer/images.py):
- `insert_image_upload(page, image_path)`
- `toggle_image_crop(page, image_locator)`
- `set_image_alt_text(page, image_locator, alt_text, decorative=False)`
- `add_image_caption(page, image_locator, caption_text)`
- `set_image_link(page, image_locator, url)`
- `delete_image(page, image_locator)`
