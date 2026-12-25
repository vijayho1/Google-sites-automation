# Google Sites Embeds Research & Automation Notes

## 1. Overview
The **Embed** element allows integrating dynamic third-party web content, iframes, interactive widgets, HTML/CSS components, and JavaScript into Google Sites.

## 2. Supported Embed Modes
1. **By URL**:
   - Embeds a full web page or responsive card preview from any URL.
   - Google Sites parses OpenGraph metadata to display either:
     - "Whole page" (live interactive iframe)
     - "Preview" (rich summary card with thumbnail and title)
2. **Embed Code**:
   - Accepts raw HTML, CSS `<style>`, and JavaScript `<script>`.
   - Rendered in a sandboxed Google Sites proxy iframe (`googleusercontent.com`).

## 3. DOM Structure & Selectors
- **Insert Sidebar Selector**:
  ```css
  [role="menuitem"][aria-label="Embed"]
  ```
- **Modal Dialog**:
  - `[role="dialog"]` with title "Embed from the web"
  - Tabs:
    - By URL: `[role="tab"]:has-text("By URL")`
    - Embed Code: `[role="tab"]:has-text("Embed code")`
  - When "Embed code" is selected:
    - Textarea: `textarea` or `[role="textbox"]`
    - Next button: `button:has-text("Next")`
    - Live preview screen
    - Insert button: `button:has-text("Insert")`

## 4. Automation Module
Implemented in [`renderer/embeds.py`](file:///home/vijay/Projects/google-sites-automation/renderer/embeds.py):
- `insert_embed_url(page, url, whole_page=True)`
- `insert_embed_code(page, html_code)`
- `get_all_embeds(page)`
- `delete_embed(page, embed_locator)`
