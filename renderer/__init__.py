"""
Google Sites Automation Renderer Package
========================================
Modular building blocks for full Google Sites automation:
- buttons: Buttons (Insert, Style, Edit, Delete)
- embeds: Embed by URL & Embed by Code
- images: Standalone Images (Upload, Crop, Alt Text, Caption, Links)
- sections: Dividers, Spacers, Section Background Styles (1, 2, 3, Image), Duplication, Deletion
- header: Page Title, Header Types (Cover, Banner, Title Only), Banner Image, Site Branding
- footer: Global Site Footer, Styling, Page Visibility
- widgets: Social Links, Table of Contents, Image Carousel, YouTube, Google Maps
- themes: Global Themes, Color Palettes, Font Presets
- text: Typography engine, Phrase styling, Colors, Fonts, Sizes
- pages: Multi-page management, Subpages, Navigation, Hierarchy
"""

from renderer.buttons import insert_button, set_button_style, edit_button, delete_button, get_all_buttons, get_newest_button
from renderer.embeds import insert_embed_url, insert_embed_code, trim_embed_tile, get_all_embeds, get_newest_embed, delete_embed
from renderer.images import insert_image_upload, toggle_image_crop, adjust_image_aspect_ratio, set_image_alt_text, add_image_caption, set_image_link, delete_image, get_all_images, get_newest_image
from renderer.sections import insert_divider, insert_spacer, set_section_background, set_section_shade, duplicate_section, delete_section, get_all_sections, get_newest_section
from renderer.header import set_page_title, set_header_type, change_header_image, set_site_name
from renderer.footer import add_footer, edit_footer, set_footer_style, toggle_footer_visibility_on_page
from renderer.widgets import insert_social_links, insert_table_of_contents, insert_image_carousel, insert_youtube, insert_map
from renderer.themes import select_theme, set_theme_color, set_theme_font_style
from renderer.text import insert_text, type_text, insert_text_in_empty_space, insert_side_by_side_text, format_phrase, get_editor
from renderer.builder import build_site_from_json, open_google_sites
