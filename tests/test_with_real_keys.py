"""
Comprehensive Test Suite with Real API Keys
===========================================
Tests:
1. Load chain with real Alpaca data
2. Graph rendering verification
3. AI Recommendations with real data
4. Sentiment data loading
5. All tabs functionality
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("❌ Playwright not installed")
    sys.exit(1)


def test_comprehensive():
    """Comprehensive test with real API keys"""
    
    print("\n" + "=" * 80)
    print("🧪 COMPREHENSIVE TEST WITH REAL API KEYS")
    print("=" * 80 + "\n")
    
    results = {
        'load_chain': False,
        'graphs': False,
        'expiration_dropdown': False,
        'tables': False,
        'ai_recommendations': False,
        'scanner_tab': False,
        'command_tab': False
    }
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.set_viewport_size({"width": 1920, "height": 1080})
        
        try:
            # ===== TEST 1: STRATEGY TAB - LOAD CHAIN =====
            print("=" * 80)
            print("TEST 1: STRATEGY TAB - LOAD CHAIN & GRAPHS")
            print("=" * 80)
            
            page.goto("http://localhost:8053", wait_until="networkidle", timeout=15000)
            page.wait_for_timeout(2000)
            
            # Navigate to Strategy tab
            strategy_tab = page.locator("text=Strategy").first
            if strategy_tab.count() > 0:
                strategy_tab.click()
                page.wait_for_timeout(1500)
                print("✅ Strategy tab opened")
            
            # Fill ticker and load chain
            ticker_input = page.locator("#alpaca-ticker-input").first
            if ticker_input.count() > 0:
                ticker_input.fill("AAPL")
                print("✅ Ticker set to AAPL")
            
            load_button = page.locator("#alpaca-load-button").first
            if load_button.count() > 0 and load_button.is_visible():
                print("⏳ Clicking Load Chain button...")
                load_button.click()
                page.wait_for_timeout(8000)  # Wait longer for real API call
                
                # Check status
                status = page.locator("#alpaca-status-message").first
                if status.count() > 0:
                    status_text = status.inner_text()
                    print(f"📊 Status: {status_text}")
                    if "✅" in status_text or "Loaded" in status_text:
                        results['load_chain'] = True
                        print("✅ Load chain SUCCESS")
            
            # Check expiration dropdown
            page.wait_for_timeout(2000)
            dropdown = page.locator("#alpaca-expiration-dropdown").first
            if dropdown.count() > 0:
                dropdown_info = page.evaluate("""() => {
                    const dropdown = document.getElementById('alpaca-expiration-dropdown');
                    if (!dropdown) return { found: false };
                    const dataCount = dropdown.getAttribute('data-options-count');
                    return {
                        found: true,
                        dataOptionsCount: dataCount ? parseInt(dataCount) : 0
                    };
                }""")
                
                if dropdown_info.get('dataOptionsCount', 0) > 0:
                    results['expiration_dropdown'] = True
                    print(f"✅ Expiration dropdown: {dropdown_info['dataOptionsCount']} options")
            
            # Check for graphs
            page.wait_for_timeout(2000)
            plotly_check = page.evaluate("""() => {
                const plots = document.querySelectorAll('.js-plotly-plot');
                return {
                    count: plots.length,
                    visible: Array.from(plots).filter(p => p.offsetParent !== null).length
                };
            }""")
            
            if plotly_check['visible'] > 0:
                results['graphs'] = True
                print(f"✅ Graphs rendered: {plotly_check['visible']} visible")
            
            # Check for tables
            table = page.locator(".dash-table").first
            if table.count() > 0 and table.is_visible():
                results['tables'] = True
                print("✅ Options table visible")
            
            # Take screenshot
            screenshot_path = PROJECT_ROOT / "test_screenshots" / "real_keys_strategy.png"
            screenshot_path.parent.mkdir(exist_ok=True)
            page.screenshot(path=str(screenshot_path), full_page=True)
            print(f"📸 Screenshot: {screenshot_path}")
            
            # ===== TEST 2: AI RECOMMENDATIONS =====
            print("\n" + "=" * 80)
            print("TEST 2: AI RECOMMENDATIONS")
            print("=" * 80)
            
            page.wait_for_timeout(2000)
            
            # Look for AI recommendations button
            ai_button_selectors = [
                "text=AI Recommendations",
                "text=Get AI Recommendations",
                "#ai-recommendations-button",
                "[id*='ai'][id*='rec']"
            ]
            
            ai_button_found = False
            for selector in ai_button_selectors:
                buttons = page.locator(selector).all()
                for btn in buttons:
                    try:
                        if btn.is_visible():
                            print(f"✅ Found AI recommendations button: {selector}")
                            btn.click()
                            page.wait_for_timeout(5000)
                            ai_button_found = True
                            break
                    except:
                        pass
                if ai_button_found:
                    break
            
            if ai_button_found:
                # Check for AI recommendations output
                ai_output_selectors = [
                    "#ai-recommendations-output",
                    "[id*='ai'][id*='output']",
                    "[id*='recommendations'][id*='output']"
                ]
                
                for selector in ai_output_selectors:
                    elements = page.locator(selector).all()
                    for elem in elements:
                        try:
                            if elem.is_visible():
                                text = elem.inner_text()
                                if len(text) > 50:  # Has meaningful content
                                    results['ai_recommendations'] = True
                                    print(f"✅ AI recommendations displayed ({len(text)} chars)")
                                    break
                        except:
                            pass
            else:
                print("⚠️  AI recommendations button not found in current view")
            
            # ===== TEST 3: SCANNER TAB =====
            print("\n" + "=" * 80)
            print("TEST 3: SCANNER TAB (NEWS & SENTIMENT)")
            print("=" * 80)
            
            scanner_tab = page.locator("text=Scanner").first
            if scanner_tab.count() > 0:
                scanner_tab.click()
                page.wait_for_timeout(3000)
                print("✅ Scanner tab opened")
                
                # Check for news/sentiment content
                news_indicators = [
                    ".news-item",
                    "[class*='sentiment']",
                    "[id*='news']",
                    "[id*='scanner']"
                ]
                
                content_found = False
                for selector in news_indicators:
                    elements = page.locator(selector).all()
                    if len(elements) > 0:
                        content_found = True
                        print(f"✅ Found content: {selector} ({len(elements)} items)")
                        break
                
                if content_found:
                    results['scanner_tab'] = True
                
                # Take screenshot
                screenshot_path = PROJECT_ROOT / "test_screenshots" / "real_keys_scanner.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"📸 Screenshot: {screenshot_path}")
            
            # ===== TEST 4: COMMAND TAB =====
            print("\n" + "=" * 80)
            print("TEST 4: COMMAND TAB (POSITIONS & RISK)")
            print("=" * 80)
            
            command_tab = page.locator("text=Command").first
            if command_tab.count() > 0:
                command_tab.click()
                page.wait_for_timeout(3000)
                print("✅ Command tab opened")
                results['command_tab'] = True
                
                # Take screenshot
                screenshot_path = PROJECT_ROOT / "test_screenshots" / "real_keys_command.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"📸 Screenshot: {screenshot_path}")
            
            # ===== FINAL SUMMARY =====
            print("\n" + "=" * 80)
            print("📊 FINAL TEST RESULTS")
            print("=" * 80 + "\n")
            
            total_tests = len(results)
            passed_tests = sum(1 for v in results.values() if v)
            
            for test_name, passed in results.items():
                status = "✅ PASS" if passed else "❌ FAIL"
                print(f"{status}  {test_name.replace('_', ' ').title()}")
            
            print("\n" + "-" * 80)
            print(f"OVERALL: {passed_tests}/{total_tests} tests passed ({passed_tests*100//total_tests}%)")
            print("=" * 80)
            
            # Keep browser open for inspection
            print("\n🔍 Browser will remain open for 30 seconds for inspection...")
            page.wait_for_timeout(30000)
            
        except Exception as e:
            print(f"\n❌ Error during test: {e}")
            import traceback
            traceback.print_exc()
        finally:
            browser.close()


if __name__ == "__main__":
    test_comprehensive()
