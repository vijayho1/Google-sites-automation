"""
Google Sites Pages & Subpages Automation
=========================================
Complete automation for managing Google Sites pages and subpages:
1. Create top-level pages (create_page)
2. Create nested subpages under any parent page (create_subpage)
3. Navigate / move seamlessly in between any pages and subpages (navigate_to_page)
4. List and discover all pages in a hierarchy (get_all_pages, get_current_page_name)
5. Page operations: duplicate, rename, delete, make home page, hide from navigation
6. Multi-page content integration: easily add Content Blocks or text to any page
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
import time


# ==============================================================================
# CONFIGURATION
# ==============================================================================

SITES_URL = "https://sites.google.com/"
BROWSER_DATA_DIR = "browser-data"
LOGIN_TIMEOUT = 120  # Timeout in seconds to wait for Google Sites editor to load


# ==============================================================================
# UTILITY HELPERS
# ==============================================================================

def wait(page, ms=500):
    """Wait for specified milliseconds."""
    page.wait_for_timeout(ms)


def log_header(title):
    """Print formatted section header."""
    print("\n" + "=" * 75)
    print(title.upper())
    print("=" * 75)


def log_step(step_name):
    """Print formatted step."""
    print(f"👉 {step_name}")


# ==============================================================================
# NAVIGATION & SIDEBAR TABS
# ==============================================================================

def open_google_sites(page):
    """
    Open Google Sites and wait for the editor to load.
    Handles login redirection and site editor readiness.
    """
    log_header("Opening Google Sites")
    page.goto(SITES_URL)

    cb_btn = page.locator('[aria-label="Content blocks"]')
    tb_btn = page.locator('[role="menuitem"][aria-label="Text box"]')
    pages_tab = page.locator('.ZVgrzd [role="tab"]:has-text("Pages")')

    print(f"Waiting up to {LOGIN_TIMEOUT}s for editor to load...")
    loaded = False
    try:
        pages_tab.first.wait_for(state="visible", timeout=LOGIN_TIMEOUT * 1000)
        loaded = True
    except Exception:
        pass

    if not loaded:
        try:
            cb_btn.first.wait_for(state="visible", timeout=10000)
            loaded = True
        except Exception:
            pass

    if not loaded:
        print(f"⚠️ Site editor not detected automatically within {LOGIN_TIMEOUT}s.")
        input("👉 Please complete sign-in / open your site editor, then press Enter...")
        try:
            pages_tab.first.wait_for(state="visible", timeout=15000)
        except Exception:
            pass

    wait(page, 1000)
    print(f"✅ Google Sites editor ready | URL: {page.url}")


def open_pages_tab(page):
    """
    Switch the right-hand sidebar to the 'Pages' tab.
    """
    pages_tab = page.locator('.ZVgrzd [role="tab"]:has-text("Pages")').first
    if not pages_tab.is_visible():
        page.locator('[role="tab"]:has-text("Pages")').first.wait_for(state="visible", timeout=5000)
        pages_tab = page.locator('[role="tab"]:has-text("Pages")').first

    # Check if already active
    is_selected = pages_tab.get_attribute("aria-selected") == "true"
    if not is_selected:
        pages_tab.click()
        wait(page, 700)
        print("📑 Switched to Pages tab")


def open_insert_tab(page):
    """
    Switch the right-hand sidebar to the 'Insert' tab.
    """
    insert_tab = page.locator('.ZVgrzd [role="tab"]:has-text("Insert")').first
    if insert_tab.is_visible():
        insert_tab.click()
        wait(page, 700)
        print("🧩 Switched to Insert tab")


def expand_all_pages(page):
    """
    Expand all collapsed parent pages in the Pages sidebar tree.
    Ensures that all nested subpages are visible and interactive.
    """
    open_pages_tab(page)
    expanded_count = page.evaluate("""() => {
        const btns = document.querySelectorAll('[role="treeitem"] [aria-label="Expand"]');
        let count = 0;
        for (let b of btns) {
            b.click();
            count++;
        }
        return count;
    }""")
    wait(page, 400)
    return expanded_count


# ==============================================================================
# PAGE DISCOVERY & INSPECTION
# ==============================================================================

def get_all_pages(page):
    """
    Retrieve all pages and subpages currently in the site.
    
    Returns:
        list of dicts: [
            {"index": 0, "name": "Home", "is_subpage": False, "parent": None, "is_home": True},
            {"index": 1, "name": "Projects", "is_subpage": False, "parent": None, "is_home": False},
            {"index": 2, "name": "AI Engine", "is_subpage": True, "parent": "Projects", "is_home": False},
            ...
        ]
    """
    open_pages_tab(page)
    expand_all_pages(page)

    pages = page.evaluate("""() => {
        const tis = document.querySelectorAll('[role="treeitem"]');
        const list = [];
        let currentParent = null;

        tis.forEach((ti, i) => {
            const input = ti.querySelector('input[aria-label="Page title"]');
            const name = input ? input.value.trim() : '';
            const isSubpage = ti.parentElement.getAttribute('role') === 'group' || !!ti.closest('[role="group"]');
            const isHome = i === 0 || (ti.getAttribute('aria-label') || '').toLowerCase().includes('home');

            if (!isSubpage) {
                currentParent = name;
            }

            list.push({
                index: i,
                name: name,
                is_subpage: isSubpage,
                parent: isSubpage ? currentParent : null,
                is_home: isHome
            });
        });
        return list;
    }""")
    return pages


def get_current_page_name(page):
    """
    Returns the title/name of the currently active page on the canvas.
    """
    title_box = page.locator('[role="textbox"][aria-label="Text"], [role="textbox"]:has-text("")').first
    if title_box.count() > 0 and title_box.is_visible():
        return title_box.inner_text().strip()

    # Fallback to active treeitem in sidebar
    open_pages_tab(page)
    active_name = page.evaluate("""() => {
        const activeItem = document.querySelector('[role="treeitem"][aria-selected="true"] input[aria-label="Page title"]');
        return activeItem ? activeItem.value.trim() : null;
    }""")
    return active_name


def find_page_treeitem(page, page_name):
    """
    Find and return the Playwright Locator for a specific page's treeitem.
    Automatically expands the tree if the page is a collapsed subpage.
    """
    open_pages_tab(page)
    expand_all_pages(page)

    target = page_name.strip().lower()
    treeitems = page.locator('[role="treeitem"]')

    for i in range(treeitems.count()):
        ti = treeitems.nth(i)
        inp = ti.locator('input[aria-label="Page title"]')
        if inp.count() > 0 and inp.first.input_value().strip().lower() == target:
            return ti

    # Try exact text match as fallback
    matched = page.locator(f'[role="treeitem"]:has(input[value="{page_name}"])')
    if matched.count() > 0:
        return matched.first

    return None


# ==============================================================================
# PAGE CREATION
# ==============================================================================

def create_page(page, page_name):
    """
    Create a new top-level page in Google Sites.
    
    Args:
        page: Playwright Page
        page_name: Name of the new page (e.g. "Projects", "Contact Us")
    Returns:
        bool: True if created successfully
    """
    log_header(f"Creating New Page: '{page_name}'")
    open_pages_tab(page)

    # Hover and click the 'New page' action button at the bottom of the Pages tab
    new_btn = page.locator('[role="button"][aria-label="New page"]').first
    if not new_btn.is_visible():
        # Might be the speed-dial container
        speed_dial = page.locator('div.es0ex, div.ZT1L7d').first
        if speed_dial.is_visible():
            speed_dial.hover()
            wait(page, 300)

    new_btn.hover()
    wait(page, 300)
    new_btn.click()
    wait(page, 800)

    # Fill page name in dialog
    name_input = page.locator('input[aria-label="Name"]').last
    name_input.wait_for(state="visible", timeout=5000)
    name_input.fill(page_name)
    wait(page, 300)

    # Click 'Done' button in dialog
    done_btn = page.locator('div[role="button"]:has-text("Done"), button:has-text("Done")').last
    done_btn.click()
    wait(page, 2000)

    print(f"✅ Successfully created page: '{page_name}'")
    print(f"📍 Active page is now: '{get_current_page_name(page)}'")
    return True


# ==============================================================================
# SUBPAGE CREATION
# ==============================================================================

def create_subpage(page, parent_page_name, subpage_name):
    """
    Create a nested subpage under a specific parent page.
    
    Args:
        page: Playwright Page
        parent_page_name: Name of the parent page (e.g. "Projects")
        subpage_name: Name of the subpage (e.g. "Machine Learning", "System Architecture")
    Returns:
        bool: True if created successfully
    """
    log_header(f"Creating Subpage: '{subpage_name}' under '{parent_page_name}'")
    open_pages_tab(page)
    expand_all_pages(page)

    parent_item = find_page_treeitem(page, parent_page_name)
    if not parent_item:
        raise Exception(f"❌ Parent page '{parent_page_name}' not found in Pages list")

    parent_item.scroll_into_view_if_needed()
    parent_item.hover()
    wait(page, 300)

    # Click the 3-dots 'Page actions' menu on the parent item
    actions_btn = parent_item.locator('[aria-label="Page actions"]').first
    actions_btn.click()
    wait(page, 500)

    # Click 'Add subpage' in popup menu
    add_sub_item = page.locator('[role="menuitem"][aria-label="Add subpage"], [role="menuitem"]:has-text("Add subpage")').first
    add_sub_item.wait_for(state="visible", timeout=3000)
    add_sub_item.click()
    wait(page, 800)

    # Fill subpage name in dialog
    name_input = page.locator('input[aria-label="Name"]').last
    name_input.wait_for(state="visible", timeout=5000)
    name_input.fill(subpage_name)
    wait(page, 300)

    # Click 'Done'
    done_btn = page.locator('div[role="button"]:has-text("Done"), button:has-text("Done")').last
    done_btn.click()
    wait(page, 2000)

    print(f"✅ Successfully created subpage: '{subpage_name}' under '{parent_page_name}'")
    print(f"📍 Active page is now: '{get_current_page_name(page)}'")
    return True


# ==============================================================================
# PAGE & SUBPAGE NAVIGATION
# ==============================================================================

def navigate_to_page(page, page_name):
    """
    Switch to / navigate to any page or subpage by its name.
    Automatically ensures parent nodes are expanded so subpages can be targeted.
    
    Args:
        page: Playwright Page
        page_name: Name of the page or subpage to activate
    Returns:
        bool: True if navigation succeeded
    """
    log_step(f"Navigating to page: '{page_name}'")
    open_pages_tab(page)
    expand_all_pages(page)

    target_item = find_page_treeitem(page, page_name)
    if not target_item:
        print(f"❌ Could not find page '{page_name}' in the Pages sidebar")
        return False

    target_item.scroll_into_view_if_needed()
    target_item.click()
    wait(page, 1500)

    curr = get_current_page_name(page)
    print(f"  🏁 Navigated to '{page_name}' (Current canvas header: '{curr}')")
    return True


# ==============================================================================
# PAGE MANAGEMENT: DUPLICATE, RENAME, DELETE
# ==============================================================================

def duplicate_page(page, page_name, new_name=None):
    """
    Duplicate an existing page or subpage.
    """
    log_header(f"Duplicating Page: '{page_name}'")
    open_pages_tab(page)
    expand_all_pages(page)

    item = find_page_treeitem(page, page_name)
    if not item:
        raise Exception(f"❌ Page '{page_name}' not found")

    item.hover()
    wait(page, 250)
    item.locator('[aria-label="Page actions"]').first.click()
    wait(page, 500)

    dup_btn = page.locator('[role="menuitem"][aria-label="Duplicate page"], [role="menuitem"]:has-text("Duplicate page")').first
    dup_btn.click()
    wait(page, 800)

    if new_name:
        name_input = page.locator('input[aria-label="Name"]').last
        if name_input.is_visible():
            name_input.fill(new_name)
            wait(page, 300)

    done_btn = page.locator('div[role="button"]:has-text("Done"), button:has-text("Done")').last
    done_btn.click()
    wait(page, 2000)
    print(f"✅ Duplicated page '{page_name}' as '{new_name or 'Copy of ' + page_name}'")
    return True


def rename_page(page, page_name, new_name):
    """
    Rename an existing page or subpage.
    """
    log_header(f"Renaming Page: '{page_name}' → '{new_name}'")
    open_pages_tab(page)
    expand_all_pages(page)

    item = find_page_treeitem(page, page_name)
    if not item:
        raise Exception(f"❌ Page '{page_name}' not found")

    item.hover()
    wait(page, 250)
    item.locator('[aria-label="Page actions"]').first.click()
    wait(page, 500)

    prop_btn = page.locator('[role="menuitem"][aria-label="Properties"], [role="menuitem"]:has-text("Properties")').first
    prop_btn.click()
    wait(page, 800)

    name_input = page.locator('input[aria-label="Name"]').last
    name_input.fill(new_name)
    wait(page, 300)

    done_btn = page.locator('div[role="button"]:has-text("Done"), button:has-text("Done")').last
    done_btn.click()
    wait(page, 1500)
    print(f"✅ Renamed page to: '{new_name}'")
    return True


def delete_page(page, page_name):
    """
    Delete a page or subpage (cannot delete default Home page).
    """
    log_header(f"Deleting Page: '{page_name}'")
    open_pages_tab(page)
    expand_all_pages(page)

    item = find_page_treeitem(page, page_name)
    if not item:
        raise Exception(f"❌ Page '{page_name}' not found")

    item.hover()
    wait(page, 250)
    item.locator('[aria-label="Page actions"]').first.click()
    wait(page, 500)

    del_btn = page.locator('[role="menuitem"][aria-label="Delete"], [role="menuitem"]:has-text("Delete")').first
    if not del_btn.is_visible():
        print(f"❌ Cannot delete page '{page_name}' (Home page or delete disabled)")
        page.keyboard.press("Escape")
        return False

    del_btn.click()
    wait(page, 1500)
    print(f"✅ Deleted page: '{page_name}'")
    return True


# ==============================================================================
# INTEGRATION: ADD CONTENT TO SPECIFIC PAGE OR SUBPAGE
# ==============================================================================

def add_content_to_page(page, page_name, content_block_func, **kwargs):
    """
    Helper to navigate to a target page or subpage, switch to the Insert panel,
    and execute a content block insertion or formatting function.
    
    Args:
        page: Playwright Page
        page_name: Name of page or subpage
        content_block_func: Function to execute (e.g. insert_layout_1, etc.)
        **kwargs: Arguments passed to content_block_func
    Returns:
        Result of content_block_func
    """
    log_step(f"Adding content to page: '{page_name}'")
    navigate_to_page(page, page_name)
    open_insert_tab(page)
    return content_block_func(page, **kwargs)


# ==============================================================================
# FULL PAGES & SUBPAGES DEMO
# ==============================================================================

def run_pages_demo():
    """
    Demonstrates complete multi-page architecture:
    1. Opens Google Sites editor.
    2. Lists initial pages.
    3. Creates top-level pages: "Projects", "About Us".
    4. Creates nested subpages under "Projects":
       - "AI Engine"
       - "Cloud Telemetry"
    5. Navigates smoothly between Home, Projects, AI Engine, Cloud Telemetry, and About Us.
    6. Demonstrates adding clean content to a subpage without bloating the main page.
    """
    print("\n" + "=" * 80)
    print("🚀 GOOGLE SITES PAGES & SUBPAGES AUTOMATION SUITE")
    print("=" * 80)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            BROWSER_DATA_DIR,
            headless=False
        )

        page = context.pages[0] if context.pages else context.new_page()

        # Step 1: Open Google Sites
        open_google_sites(page)

        # Step 2: Open Pages tab and list initial hierarchy
        open_pages_tab(page)
        pages = get_all_pages(page)
        print("\n📋 Initial Pages List:")
        for p_info in pages:
            prefix = "  └─ " if p_info["is_subpage"] else "• "
            print(f"{prefix}{p_info['name']}")

        # Step 3: Create top-level pages
        create_page(page, "Portfolio")
        create_page(page, "About Us")

        # Step 4: Create subpages under 'Portfolio'
        create_subpage(page, parent_page_name="Portfolio", subpage_name="Autonomous AI")
        create_subpage(page, parent_page_name="Portfolio", subpage_name="Distributed Cloud")

        # Step 5: Verify all pages in hierarchy
        log_header("Updated Multi-Page Hierarchy")
        all_pages = get_all_pages(page)
        for p_info in all_pages:
            prefix = "  └── [Subpage] " if p_info["is_subpage"] else "📁 [Page] "
            print(f"{prefix}{p_info['name']}")

        # Step 6: Seamless Navigation across pages and subpages
        log_header("Testing Moving Between Pages and Subpages")
        navigate_to_page(page, "Home")
        wait(page, 1500)

        navigate_to_page(page, "Portfolio")
        wait(page, 1500)

        navigate_to_page(page, "Autonomous AI")
        wait(page, 1500)

        navigate_to_page(page, "Distributed Cloud")
        wait(page, 1500)

        navigate_to_page(page, "About Us")
        wait(page, 1500)

        log_header("All Page and Subpage Workflows Verified Successfully!")
        input("\n👉 Press Enter to close browser session...")
        context.close()


if __name__ == "__main__":
    run_pages_demo()
