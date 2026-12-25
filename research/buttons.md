# Google Sites Buttons Research & Automation Notes

## 1. Overview
The **Button** element in Google Sites is one of the most critical UI elements used for primary calls-to-action (CTA), navigation, external resource linking, and downloads.

## 2. DOM Structure & Selectors
- **Insert Sidebar Selector**:
  ```css
  [role="menuitem"][aria-label="Button"]
  ```
- **Insert Modal Dialog**:
  When clicked, Google Sites opens a modal dialog:
  - Role: `[role="dialog"]`
  - Name Input: `input[aria-label="Name"]` or first `input[type="text"]`
  - Link Input: `input[aria-label="Link"]` or `input[aria-autocomplete="list"]`
  - Insert Button: `button:has-text("Insert")` or `[role="button"]:has-text("Insert")`
  - Cancel Button: `button:has-text("Cancel")`

## 3. Canvas Component & Floating Toolbar
- Rendered as an interactive button inside a section tile (`TILE`).
- When clicked/focused on canvas, a floating toolbar appears:
  - **Style Selector**:
    - **Filled**: Solid background color matching theme primary color
    - **Outlined**: Transparent background with solid color border
    - **Text**: Text link without border/background
  - **Edit Button (Pencil Icon)**: Reopens dialog to modify Name and Link.
  - **Delete Button (Trash Can Icon)**: Removes the button from the canvas.
  - **Alignment & Resizing**: Can be dragged across the 12-column grid.

## 4. Automation Module
Implemented in [`renderer/buttons.py`](file:///home/vijay/Projects/google-sites-automation/renderer/buttons.py):
- `insert_button(page, name, link)`
- `set_button_style(page, button_locator, style="filled"|"outlined"|"text")`
- `edit_button(page, button_locator, new_name=None, new_link=None)`
- `delete_button(page, button_locator)`
