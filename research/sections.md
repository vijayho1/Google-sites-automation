# Google Sites Sections, Dividers & Spacers Research Notes

## 1. Overview
Canvas layout in Google Sites is divided into horizontal `<section>` rows. Each section can host content blocks, text, images, or widgets, and has its own background styling and reordering controls.

## 2. Dividers & Spacers
- **Divider**:
  - Horizontal separator line.
  - Insert menu: `[role="menuitem"][aria-label="Divider"]`.
- **Spacer**:
  - Vertical whitespace block with adjustable height.
  - Insert menu: `[role="menuitem"][aria-label="Spacer"]`.
  - Has bottom resize handle that can be dragged up or down.

## 3. Section Controls & Background Styling
Every canvas section has a left hover toolbar:
- **Section Background (Palette Icon)**:
  - **Style 1**: Default plain background (light/white).
  - **Style 2**: Emphasis 1 (light tinted accent background).
  - **Style 3**: Emphasis 2 (high-contrast dark or primary theme accent).
  - **Image**: Custom uploaded or selected background image.
- **Duplicate Section**:
  - Clones the entire section and all contained components immediately below.
- **Delete Section**:
  - Deletes the section from the page.

## 4. Automation Module
Implemented in [`renderer/sections.py`](file:///home/vijay/Projects/google-sites-automation/renderer/sections.py):
- `insert_divider(page)`
- `insert_spacer(page, height_px=None)`
- `set_section_background(page, section, style="style_1"|"style_2"|"style_3"|"image")`
- `duplicate_section(page, section)`
- `delete_section(page, section)`
- `get_all_sections(page)`
