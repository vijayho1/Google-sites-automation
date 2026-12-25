# Google Sites Header & Banner Research Notes

## 1. Overview
The **Header** forms the hero section at the top of every Google Site page. It contains the site branding, page title, and background banner.

## 2. Header Components & Features
1. **Page Title**:
   - High-emphasis heading rendered inside header container.
   - Text editing and font styling via contenteditable textbox.
2. **Header Types**:
   - **Cover**: Full-screen hero section.
   - **Large banner**: Extended height hero banner.
   - **Banner**: Standard default hero banner height.
   - **Title only**: Minimalist header with no background banner image.
3. **Banner Image**:
   - Upload local image or select from Google Drive.
   - Reset button to restore theme default background.
   - Readability adjustment toggle (sparkle icon) to darken background for text contrast.
4. **Site Branding**:
   - Site Name input at top-left.
   - Add Logo button for custom brand favicon/logo.

## 3. Automation Module
Implemented in [`renderer/header.py`](file:///home/vijay/Projects/google-sites-automation/renderer/header.py):
- `set_page_title(page, title_text)`
- `set_header_type(page, header_type="banner"|"large_banner"|"cover"|"title_only")`
- `change_header_image(page, image_path=None, reset=False)`
- `set_site_name(page, site_name)`
