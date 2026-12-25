# Google Sites Themes Research Notes

## 1. Overview
The **Themes** tab controls site-wide styling, default font families, accent colors, and component aesthetic treatments.

## 2. Available Themes
- **Simple**: Clean, minimal modern theme.
- **Aristotle**: Elegant, serif accents with subtle borders.
- **Diplomat**: Classic formal corporate styling.
- **Vision**: Bold, contemporary tech-forward theme.
- **Level**: Geometric, structured layouts.
- **Impression**: Strong contrast, bold titles and underlines.

## 3. Customization Options
- **Theme Accent Color**: Choose from 5 preset circles or input a custom 6-digit hex color code.
- **Font Style**: Preset typography combinations ('Light', 'Classic', 'Heavy').

## 4. Automation Module
Implemented in [`renderer/themes.py`](file:///home/vijay/Projects/google-sites-automation/renderer/themes.py):
- `select_theme(page, theme_name)`
- `set_theme_color(page, color_index=0, custom_hex=None)`
- `set_theme_font_style(page, font_style="light"|"classic"|"heavy")`
