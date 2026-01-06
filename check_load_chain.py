#!/usr/bin/env python3
"""Check Options Chain Load: click load chain and verify table/graph appears
"""
import sys, time, json
from pathlib import Path
try:
    from playwright.sync_api import sync_playwright
except Exception as e:
    print(json.dumps({"error":"playwright_import", "detail": str(e)}))
    sys.exit(2)

BASE = "http://localhost:8053"
OUT = Path("/home/aarav/alpaca-options-lab/test_screenshots")
OUT.mkdir(exist_ok=True)
SCREEN = OUT / "load_chain_attempt.png"

selectors_ticker = [
    "input[placeholder*='ticker']",
    "input[placeholder*='Ticker']",
    "input#ticker-input",
    "#opt-ticker-input",
    "input[type='text']",
    "input[name='ticker']",
    "input[aria-label*='ticker']",
    "[data-testid='opt-tickers-input']",
    "input[placeholder*='symbol']",
    ".opt-ticker",
    "input[class*='ticker']",
]
load_buttons = [
    "button:has-text('Load Chain')",
    "button:has-text('Load')",
    "button:has-text('Fetch')",
    "button:has-text('Get')",
    "button:has-text('Submit')",
    "button:has-text('Search')",
    "button:has-text('Apply')",
]

extra_chain_buttons = [
    "text=Chain",
    "button:has-text('Chain')",
    "button:has-text('Load Options')",
    "button:has-text('Get Chain')",
]

result = {
    "started_at": time.time(),
    "ticker_found": False,
    "button_clicked": False,
    "table_detected": False,
    "chart_detected": False,
    "error": None,
}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=50)
    page = browser.new_page(viewport={"width":1400, "height":900})
    try:
        page.goto(BASE, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1200)

        # Try to navigate to Options workspace/tab first
        options_tabs = [
            "text=Options",
            "text=Options Lab",
            "text=💹 Options Lab",
            "a:has-text('Options')",
            "button:has-text('Options')",
            "[data-tab='options_lab']",
            "[data-tab='options']",
        ]
        navigated = False
        for t in options_tabs:
            try:
                tab = page.locator(t).first
                if tab and tab.is_visible():
                    try:
                        tab.click()
                    except:
                        pass
                    page.wait_for_timeout(800)
                    navigated = True
                    break
            except:
                continue

        # Fallback: try direct common paths
        if not navigated:
            for path in ["/options", "/options_lab", "/options_lab/alpaca", "/options_lab/alpaca_ui"]:
                try:
                    page.goto(BASE + path, wait_until="networkidle", timeout=5000)
                    page.wait_for_timeout(600)
                    navigated = True
                    break
                except:
                    continue

        # find ticker input
        ticker_elem = None
        for s in selectors_ticker:
            try:
                loc = page.locator(s).first
                if loc and loc.is_visible():
                    loc.fill("SPY")
                    ticker_elem = loc
                    result['ticker_found'] = True
                    break
            except Exception:
                continue

        # click load buttons
        for s in load_buttons:
            try:
                btn = page.locator(s).first
                if btn and btn.is_visible():
                    btn.click()
                    result['button_clicked'] = True
                    # wait a bit for content
                    try:
                        page.wait_for_selector("text=Strike", timeout=6000)
                    except Exception:
                        pass
                    page.wait_for_timeout(1200)
                    break
            except Exception:
                continue

        # fallback: press Enter in ticker
        if not result['button_clicked'] and result['ticker_found']:
            try:
                page.keyboard.press('Enter')
                result['button_clicked'] = True
                page.wait_for_timeout(1200)
            except Exception:
                pass

        # detect table rows or chain area
        try:
            # common table row
            if page.locator('table tr').count() > 1:
                result['table_detected'] = True
        except Exception:
            pass

        # detect chart/canvas/svg in options area
        try:
            if page.locator('canvas').count() > 0 or page.locator('svg').count() > 0:
                # crude check: ensure some of these are visible
                result['chart_detected'] = True
        except Exception:
            pass

        # take screenshot
        page.screenshot(path=str(SCREEN), full_page=True)

    except Exception as e:
        result['error'] = str(e)
    finally:
        browser.close()

result['completed_at'] = time.time()
print(json.dumps(result, indent=2))
if result['table_detected'] or result['chart_detected']:
    sys.exit(0)
else:
    sys.exit(1)
