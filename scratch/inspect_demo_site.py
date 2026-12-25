"""
Inspects the demo Google Site at https://sites.google.com/kletech.ac.in/maths540/home
Extracts styles, colors, fonts, layout, navigation, and structure.
"""

import json
import os
import sys
from playwright.sync_api import sync_playwright

URL = "https://sites.google.com/kletech.ac.in/maths540/home"
BROWSER_DATA_DIR = "browser-data"

def inspect():
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR,
            headless=False,
            viewport={"width": 1440, "height": 900},
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        page = context.pages[0] if context.pages else context.new_page()

        print(f"Navigating to: {URL}...")
        try:
            page.goto(URL, wait_until="networkidle", timeout=30000)
        except Exception:
            page.goto(URL, wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(3000)

        # Save screenshot of the demo site
        screenshot_path = "scratch/demo_site_screenshot.png"
        page.screenshot(path=screenshot_path, full_page=True)
        print(f"📸 Full page screenshot saved to {screenshot_path}")

        # Extract comprehensive design & structural data
        extracted_data = page.evaluate("""() => {
            const result = {
                title: document.title,
                url: window.location.href,
                header: {},
                navigation: [],
                sections: [],
                theme_info: {},
                typography: {},
                color_palette: new Set()
            };

            // 1. Navigation items
            const navLinks = document.querySelectorAll('nav a, header a, [role="navigation"] a');
            navLinks.forEach(a => {
                const text = a.innerText.trim();
                const href = a.href;
                if (text && !result.navigation.some(n => n.text === text)) {
                    result.navigation.push({ text, href });
                }
            });

            // 2. Banner / Header
            const headerBanner = document.querySelector('header, [role="banner"], div[data-view-type="banner"], .Q21mpe');
            if (headerBanner) {
                const titleEl = headerBanner.querySelector('h1, h2, [role="heading"], .j6NFV');
                const titleText = titleEl ? titleEl.innerText.trim() : '';
                const computed = window.getComputedStyle(headerBanner);
                result.header = {
                    title: titleText,
                    bg_color: computed.backgroundColor,
                    bg_image: computed.backgroundImage,
                    height: headerBanner.offsetHeight
                };
            }

            // 3. Sections & Content Blocks
            const sectionEls = document.querySelectorAll('section, [role="region"], div.Q21mpe, div[data-view-type="section"]');
            sectionEls.forEach((sec, idx) => {
                const computed = window.getComputedStyle(sec);
                const bgCol = computed.backgroundColor;
                if (bgCol) result.color_palette.add(bgCol);

                const secData = {
                    index: idx,
                    bg_color: bgCol,
                    bg_image: computed.backgroundImage !== 'none' ? computed.backgroundImage : null,
                    headings: [],
                    paragraphs: [],
                    buttons: [],
                    images: [],
                    embeds: [],
                    tables: []
                };

                // Headings inside section
                sec.querySelectorAll('h1, h2, h3, h4').forEach(h => {
                    const compH = window.getComputedStyle(h);
                    secData.headings.push({
                        tag: h.tagName,
                        text: h.innerText.trim(),
                        fontFamily: compH.fontFamily,
                        fontSize: compH.fontSize,
                        fontWeight: compH.fontWeight,
                        color: compH.color
                    });
                    result.color_palette.add(compH.color);
                });

                // Paragraphs / Normal text
                sec.querySelectorAll('p, div.j6NFV, div[role="textbox"]').forEach(p => {
                    const text = p.innerText.trim();
                    if (text && !secData.headings.some(h => h.text.includes(text))) {
                        const compP = window.getComputedStyle(p);
                        secData.paragraphs.push({
                            text: text.slice(0, 300),
                            fontFamily: compP.fontFamily,
                            fontSize: compP.fontSize,
                            color: compP.color
                        });
                        result.color_palette.add(compP.color);
                    }
                });

                // Buttons
                sec.querySelectorAll('a[role="button"], button, div.VfPpkd-LgbsSe').forEach(b => {
                    const compB = window.getComputedStyle(b);
                    secData.buttons.push({
                        text: b.innerText.trim(),
                        href: b.getAttribute('href'),
                        bg_color: compB.backgroundColor,
                        color: compB.color,
                        borderRadius: compB.borderRadius
                    });
                    result.color_palette.add(compB.backgroundColor);
                });

                // Images
                sec.querySelectorAll('img').forEach(img => {
                    secData.images.push({
                        src: img.src,
                        alt: img.alt,
                        width: img.offsetWidth,
                        height: img.offsetHeight
                    });
                });

                // Embeds / iframes (Google Drive, Docs, Forms, Sheets)
                sec.querySelectorAll('iframe').forEach(ifr => {
                    secData.embeds.push({
                        src: ifr.src,
                        title: ifr.title,
                        width: ifr.offsetWidth,
                        height: ifr.offsetHeight
                    });
                });

                // Tables
                sec.querySelectorAll('table').forEach(tbl => {
                    secData.tables.push({
                        rows: tbl.querySelectorAll('tr').length,
                        cols: tbl.querySelectorAll('th, td').length
                    });
                });

                if (secData.headings.length || secData.paragraphs.length || secData.buttons.length || secData.images.length || secData.embeds.length) {
                    result.sections.push(secData);
                }
            });

            // Convert set to array
            result.color_palette = Array.from(result.color_palette);
            return result;
        }""")

        output_path = "scratch/extracted_demo_site.json"
        with open(output_path, "w") as f:
            json.dump(extracted_data, f, indent=2)

        print(f"✅ Extracted data written to {output_path}")
        print("\n=== SUMMARY OF DEMO SITE ===")
        print(f"Title: {extracted_data.get('title')}")
        print(f"Header: {extracted_data.get('header')}")
        print(f"Navigation items ({len(extracted_data.get('navigation', []))}): {[n['text'] for n in extracted_data.get('navigation', [])]}")
        print(f"Sections detected: {len(extracted_data.get('sections', []))}")
        print(f"Colors found: {len(extracted_data.get('color_palette', []))}")

        context.close()

if __name__ == "__main__":
    inspect()
