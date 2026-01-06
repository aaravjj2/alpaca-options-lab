#!/usr/bin/env python3
"""Focused check: navigate to Strategy tab, click Load Chain, verify table/graph"""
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
SCREEN = OUT / "load_chain_strategy.png"
CONSOLE_LOG = OUT / "strategy_console.log"
NETWORK_LOG = OUT / "strategy_network.log"

strategy_tab_selectors = [
    "text=Strategy",
    "text=⚡ Strategy Lab",
    "a:has-text('Strategy')",
    "button:has-text('Strategy')",
    "[data-tab='strategy_lab']",
    "[data-tab='strategy']",
]

# In the Strategy workspace the chain controls may be named differently
ticker_selectors = [
    "input[placeholder*='ticker']",
    "input[placeholder*='Ticker']",
    "input#ticker-input",
    "#opt-ticker-input",
    "input[name='ticker']",
    "input[aria-label*='ticker']",
    "input[placeholder*='symbol']",
    "input[class*='ticker']",
]

load_buttons = [
    "button:has-text('Load Chain')",
    "button:has-text('Load')",
    "button:has-text('Fetch Chain')",
    "button:has-text('Fetch')",
    "button:has-text('Get Chain')",
    "button:has-text('Get')",
    "button:has-text('Search')",
    "button:has-text('Apply')",
    "button:has-text('Load Options')",
]

result = {
    "started_at": time.time(),
    "navigated_to_strategy": False,
    "ticker_found": False,
    "button_clicked": False,
    "table_detected": False,
    "chart_detected": False,
    "error": None,
}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=50)
    page = browser.new_page(viewport={"width":1400, "height":900})
    # capture console and network
    try:
        console_f = open(CONSOLE_LOG, "w", encoding="utf8")
    except:
        console_f = None
    try:
        net_f = open(NETWORK_LOG, "w", encoding="utf8")
    except:
        net_f = None

    def _on_console(msg):
        try:
            line = f"CONSOLE [{msg.type}] {msg.text}\n"
            if console_f:
                console_f.write(line)
                console_f.flush()
        except:
            pass

    def _on_request(req):
        try:
            line = f"REQUEST {req.method} {req.url}\n"
            if net_f:
                net_f.write(line)
                net_f.flush()
        except:
            pass

    def _on_response(res):
        try:
            line = f"RESPONSE {res.status} {res.url}\n"
            if net_f:
                net_f.write(line)
                net_f.flush()
            # capture body for Dash callback responses to help diagnose
            try:
                if '_dash-update-component' in res.url:
                    body = res.text()
                    snippet = body[:4000]
                    if net_f:
                        net_f.write(f"RESPONSE_BODY_START\n{snippet}\nRESPONSE_BODY_END\n")
                        net_f.flush()
            except:
                pass
        except:
            pass

    try:
        page.on("console", _on_console)
        page.on("request", _on_request)
        page.on("response", _on_response)
    except:
        pass
    try:
        page.goto(BASE, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(800)

        # Navigate to Strategy tab
        for s in strategy_tab_selectors:
            try:
                el = page.locator(s).first
                if el and el.is_visible():
                    try:
                        el.click()
                    except:
                        pass
                    page.wait_for_timeout(900)
                    result['navigated_to_strategy'] = True
                    break
            except:
                continue

        # If navigation not found, try direct path
        if not result['navigated_to_strategy']:
            try:
                page.goto(BASE + "/strategy", wait_until="networkidle", timeout=5000)
                page.wait_for_timeout(800)
                result['navigated_to_strategy'] = True
            except:
                pass

        # find ticker input in strategy workspace
        for sel in ticker_selectors:
            try:
                loc = page.locator(sel).first
                if loc and loc.is_visible():
                    loc.fill("SPY")
                    page.wait_for_timeout(300)
                    result['ticker_found'] = True
                    break
            except:
                continue

        # Try load buttons
        for sel in load_buttons:
            try:
                btn = page.locator(sel).first
                if btn and btn.is_visible():
                    try:
                        btn.click()
                    except:
                        pass
                    result['button_clicked'] = True
                    # wait for content
                    # give more time for network fetch and rendering
                    try:
                        page.wait_for_selector("text=Strike", timeout=12000)
                    except:
                        pass
                    page.wait_for_timeout(2500)
                    break
            except:
                continue

        # fallback: Enter key
        if not result['button_clicked'] and result['ticker_found']:
            try:
                page.keyboard.press('Enter')
                result['button_clicked'] = True
                page.wait_for_timeout(1200)
            except:
                pass

        # detect table
        try:
            if page.locator('table tr').count() > 1:
                result['table_detected'] = True
        except:
            pass

        # detect chart/canvas/svg
        try:
            if page.locator('canvas').count() > 0 or page.locator('svg').count() > 0:
                result['chart_detected'] = True
        except:
            pass

        # Additional interactions to reveal chain table if only chart shown
        if result['chart_detected'] and not result['table_detected']:
            # Try expiration dropdowns
            exp_selectors = [
                "select[name='expiration']",
                "select#expiration",
                "[data-testid='chain-expiration-dropdown']",
                "button:has-text('Expiration')",
                "text=Expiration",
            ]
            for sel in exp_selectors:
                try:
                    el = page.locator(sel).first
                    if el and el.is_visible():
                        try:
                            el.click()
                        except:
                            pass
                        page.wait_for_timeout(700)
                        # pick first option if available
                        try:
                            opt = page.locator(f"{sel} option").nth(1)
                            if opt and opt.is_visible():
                                opt.click()
                                page.wait_for_timeout(900)
                        except:
                            # try generic option list
                            try:
                                page.locator('ul[role="listbox"] li').first.click()
                                page.wait_for_timeout(900)
                            except:
                                pass
                        break
                except:
                    continue

            # Try toggles / view buttons to switch to table
            view_buttons = [
                "button:has-text('Table')",
                "button:has-text('View Table')",
                "button:has-text('Toggle View')",
                "button:has-text('Show Table')",
                "text=Table",
            ]
            for vb in view_buttons:
                try:
                    b = page.locator(vb).first
                    if b and b.is_visible():
                        try:
                            b.click()
                        except:
                            pass
                        page.wait_for_timeout(900)
                        break
                except:
                    continue

            # Try expanding any collapsed chain area
            try:
                expand = page.locator("button:has-text('Expand')").first
                if expand and expand.is_visible():
                    expand.click()
                    page.wait_for_timeout(700)
            except:
                pass

            # Recheck for table rows
            try:
                if page.locator('table tr').count() > 1:
                    result['table_detected'] = True
            except:
                pass

        # extra wait and one more screenshot after interactions
        page.wait_for_timeout(1200)
        page.screenshot(path=str(SCREEN), full_page=True)

    except Exception as e:
        result['error'] = str(e)
    finally:
        # close logs
        try:
            if console_f:
                console_f.close()
        except:
            pass
        try:
            if net_f:
                net_f.close()
        except:
            pass
        browser.close()

result['completed_at'] = time.time()
print(json.dumps(result, indent=2))
# exit code indicates success when table or chart detected
if result['table_detected'] or result['chart_detected']:
    sys.exit(0)
else:
    sys.exit(1)
