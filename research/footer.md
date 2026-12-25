# Google Sites Footer Research Notes

## 1. Overview
The **Footer** is a persistent site-wide section located at the bottom of pages, commonly used for copyright notices, legal links, disclaimers, and contact details.

## 2. Controls & Selectors
- **Add Footer**:
  - Located by scrolling to the canvas bottom.
  - Button appears on hover: `button:has-text("Add footer")`.
- **Text Editor**:
  - Contenteditable textbox inside `footer`.
- **Hover Toolbar**:
  - **Background Style**: Style 1, Style 2, Style 3.
  - **Hide Footer on this page**: Eye icon toggle allowing per-page suppression of the global footer.
  - **Delete Footer**: Trash icon.

## 3. Automation Module
Implemented in [`renderer/footer.py`](file:///home/vijay/Projects/google-sites-automation/renderer/footer.py):
- `add_footer(page, footer_text)`
- `edit_footer(page, footer_text)`
- `set_footer_style(page, style="style_1"|"style_2"|"style_3")`
- `toggle_footer_visibility_on_page(page)`
