#!/usr/bin/env python3
"""
Quick headless Chromium test: open app, go to Strategy, enter SPY, click Load Chain, verify Greeks.
Exits 0 on success, 1 on failure.
"""
from playwright.sync_api import sync_playwright
import sys
import time
from pathlib import Path

SCREENSHOT_DIR = Path("test_screenshots")
SCREENSHOT_DIR.mkdir(exist_ok=True)

URL = "http://localhost:8054"

def run_test():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width":1600, "height":900})
        try:
            page.goto(URL, timeout=15000)
            time.sleep(1)

            # Click Strategy tab
            try:
                page.click("text=Strategy", timeout=5000)
            except Exception:
                # try emoji label
                page.click("text=⚔️ Strategy", timeout=5000)

            time.sleep(1)

            # Fill ticker
            ticker_sel = "#alpaca-ticker-input"
            if page.query_selector(ticker_sel):
                page.fill(ticker_sel, "SPY")
            else:
                # fallback: first input[type=text]
                inp = page.query_selector("input[type='text']")
                if not inp:
                    print("Ticker input not found")
                    return 1
                inp.fill("SPY")

            time.sleep(0.3)

            # Click Load Chain
            if page.query_selector("#alpaca-load-button"):
                page.click("#alpaca-load-button")
            else:
                page.click("text=Load Chain")

            # Wait for Greeks indicators (Delta or Strike)
            try:
                page.wait_for_selector("text=Delta", timeout=10000)
            except Exception:
                # try secondary indicator
                try:
                    page.wait_for_selector("text=Strike", timeout=5000)
                except Exception:
                    print("Greeks/chain indicators not found")
                    # take screenshot for debugging
                    ss = SCREENSHOT_DIR / "spy_chain_failed.png"
                    page.screenshot(path=str(ss), full_page=True)
                    print(f"Screenshot saved: {ss}")
                    return 1

            ss = SCREENSHOT_DIR / "spy_chain_success.png"
            page.screenshot(path=str(ss), full_page=True)
            print(f"✅ SPY chain loaded — screenshot: {ss}")
            return 0
        except Exception as e:
            print(f"Error during test: {e}")
            try:
                ss = SCREENSHOT_DIR / "spy_chain_error.png"
                page.screenshot(path=str(ss), full_page=True)
                print(f"Screenshot saved: {ss}")
            except Exception:
                pass
            return 1
        finally:
            browser.close()

if __name__ == '__main__':
    rc = run_test()
    sys.exit(rc)
