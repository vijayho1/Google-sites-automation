#!/usr/bin/env python3
"""
Google Account Login Helper for Google Sites Automation
=======================================================
Launches an interactive Chromium session using a persistent user-data profile,
allowing you to log into any Google account, switch accounts, or complete 2-factor authentication.

Once logged in, credentials and session state are persisted in the profile directory
(default: `browser-data`), so that subsequent automated builds run without manual intervention.

Usage:
    # 1. Login to your default profile:
    python login.py

    # 2. Login directly to a specific Google Sites edit URL:
    python login.py --url "https://sites.google.com/d/13E_WQSWJkzQYOC5v0YyfVwR9lRDN8ndc/p/1U_lvsjuliItt3F6c8RpNXTmIE_tlpZnV/edit"

    # 3. Use an isolated profile directory (e.g. for a secondary account):
    python login.py --data-dir browser-data-secondary
"""

import os
import sys
import time
import argparse
from playwright.sync_api import sync_playwright

BROWSER_DATA_DIR = "browser-data"
DEFAULT_LOGIN_URL = "https://accounts.google.com/ServiceLogin?continue=https://sites.google.com/"


def login(data_dir: str = BROWSER_DATA_DIR, url: str = DEFAULT_LOGIN_URL, timeout: int = 300):
    print("\n" + "=" * 75)
    print("🔑 GOOGLE ACCOUNT LOGIN & SESSION MANAGER")
    print(f"   Profile Directory : {os.path.abspath(data_dir)}")
    print(f"   Target URL        : {url}")
    print("=" * 75)

    with sync_playwright() as p:
        print("\n👉 Launching visible Chromium browser...")
        context = p.chromium.launch_persistent_context(
            data_dir,
            headless=False,
            viewport={"width": 1440, "height": 900},
            args=["--no-first-run", "--no-default-browser-check"]
        )
        page = context.pages[0] if context.pages else context.new_page()

        print(f"👉 Opening: {url}...")
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
        except Exception as e:
            print(f"⚠️ Initial load notice: {e}")

        print("\n" + "-" * 70)
        print("👤 PLEASE SIGN IN TO YOUR GOOGLE ACCOUNT IN THE BROWSER WINDOW.")
        print("   • Enter your email, password, and complete 2-factor authentication.")
        print("   • Once signed in, navigate to Google Sites or confirm in this terminal.")
        print("   • Press Enter here when you're done, or let auto-detection complete.")
        print("-" * 70 + "\n")

        start_time = time.time()
        logged_in = False

        while time.time() - start_time < timeout:
            current_url = page.url

            # Detect editor or Sites dashboard
            tb_btn = page.locator('[role="menuitem"][aria-label="Text box"], [aria-label="Text box"], [role="tab"]:has-text("Insert")')
            dashboard_elem = page.locator("div.docs-homescreen-templates-templateview-showcase, [aria-label*='Google Sites' i], a[href*='sites.google.com']")

            if (tb_btn.count() > 0 and tb_btn.first.is_visible()) or (dashboard_elem.count() > 0 and dashboard_elem.first.is_visible()):
                print(f"✅ Success! Detected active Google Sites session: {current_url}")
                logged_in = True
                break

            if "sites.google.com" in current_url and "accounts.google.com" not in current_url:
                print(f"✅ Success! Reached Google Sites: {current_url}")
                logged_in = True
                break

            page.wait_for_timeout(1000)

        if not logged_in:
            try:
                input("\n👉 Press Enter once you have completed sign-in in the browser window...")
                logged_in = True
            except (KeyboardInterrupt, EOFError):
                pass

        page.wait_for_timeout(2000)
        print("\n" + "=" * 75)
        print(f"🎉 LOGIN COMPLETE! Session saved in: {os.path.abspath(data_dir)}")
        print("   You can now run site generation commands without logging in again.")
        print("=" * 75 + "\n")

        try:
            context.close()
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser(description="Log in to Google account and persist session for Google Sites automation.")
    parser.add_argument(
        "--data-dir",
        type=str,
        default=BROWSER_DATA_DIR,
        help="Profile directory to store cookies & session data (default: browser-data)"
    )
    parser.add_argument(
        "--url",
        type=str,
        default=DEFAULT_LOGIN_URL,
        help=f"Target URL to open (default: {DEFAULT_LOGIN_URL})"
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=300,
        help="Maximum wait time in seconds for auto-detecting login (default: 300s)"
    )
    args = parser.parse_args()

    login(data_dir=args.data_dir, url=args.url, timeout=args.timeout)


if __name__ == "__main__":
    main()
