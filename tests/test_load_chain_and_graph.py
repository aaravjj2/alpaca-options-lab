"""
Test Load Chain Functionality and Graph Rendering
==================================================
Tests:
1. Load chain button triggers callback
2. Data is loaded and stored
3. Expiration dropdown is populated
4. Graph/chart is rendered and visible
5. Table data is displayed
"""

import sys
import time
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("❌ Playwright not installed. Run: pip install playwright && playwright install chromium")
    sys.exit(1)


def test_load_chain_and_graph():
    """Test load chain functionality and graph rendering"""
    
    print("\n" + "=" * 80)
    print("🧪 TESTING LOAD CHAIN & GRAPH RENDERING")
    print("=" * 80 + "\n")
    
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(headless=False)  # Non-headless to see what's happening
        page = browser.new_page()
        
        # Set viewport
        page.set_viewport_size({"width": 1920, "height": 1080})
        
        try:
            # Navigate to app
            print("📍 Step 1: Navigating to http://localhost:8053")
            page.goto("http://localhost:8053", wait_until="networkidle", timeout=10000)
            page.wait_for_timeout(2000)
            
            # Click on Strategy tab
            print("📍 Step 2: Navigating to Strategy tab")
            strategy_tab = page.locator("text=Strategy").first
            if strategy_tab.count() > 0:
                strategy_tab.click()
                page.wait_for_timeout(1500)
                print("   ✅ Strategy tab clicked")
            
            # Check for ticker input
            print("\n📍 Step 3: Checking ticker input")
            ticker_input = page.locator("#alpaca-ticker-input").first
            if ticker_input.count() > 0:
                ticker_input.fill("SPY")
                print("   ✅ Ticker input found and filled with 'SPY'")
            else:
                print("   ⚠️  Ticker input not found")
            
            # Click Load Chain button
            print("\n📍 Step 4: Clicking Load Chain button")
            load_button = page.locator("#alpaca-load-button").first
            if load_button.count() > 0 and load_button.is_visible():
                print("   ✅ Load button found and visible")
                load_button.click()
                print("   ✅ Load button clicked")
                
                # Wait for loading to complete
                print("   ⏳ Waiting for data to load...")
                page.wait_for_timeout(5000)
                
                # Check status message
                status = page.locator("#alpaca-status-message").first
                if status.count() > 0:
                    status_text = status.inner_text()
                    print(f"   📊 Status: {status_text}")
                    
                    if "✅" in status_text or "Loaded" in status_text:
                        print("   ✅ Data loaded successfully!")
                    else:
                        print(f"   ⚠️  Status message: {status_text}")
            else:
                print("   ❌ Load button not found or not visible")
            
            # Check expiration dropdown
            print("\n📍 Step 5: Checking expiration dropdown")
            page.wait_for_timeout(2000)
            dropdown = page.locator("#alpaca-expiration-dropdown").first
            if dropdown.count() > 0:
                print("   ✅ Expiration dropdown found")
                
                # Check if it has options
                dropdown_info = page.evaluate("""() => {
                    const dropdown = document.getElementById('alpaca-expiration-dropdown');
                    if (!dropdown) return { found: false };
                    
                    const dataCount = dropdown.getAttribute('data-options-count');
                    const text = dropdown.textContent;
                    
                    return {
                        found: true,
                        dataOptionsCount: dataCount ? parseInt(dataCount) : 0,
                        textContent: text ? text.substring(0, 50) : '',
                        visible: dropdown.offsetParent !== null
                    };
                }""")
                
                if dropdown_info.get('dataOptionsCount', 0) > 0:
                    print(f"   ✅ Dropdown has {dropdown_info['dataOptionsCount']} options")
                    print(f"   📝 Content preview: {dropdown_info.get('textContent', 'N/A')}")
                else:
                    print(f"   ⚠️  Dropdown found but may not have options yet")
            else:
                print("   ❌ Expiration dropdown not found")
            
            # Check for graph/chart
            print("\n📍 Step 6: Checking for graph/chart rendering")
            page.wait_for_timeout(2000)
            
            # Look for various chart containers
            graph_selectors = [
                "#alpaca-volatility-surface",
                "#alpaca-iv-chart",
                "#alpaca-greeks-chart",
                "[id*='graph']",
                "[id*='chart']",
                ".js-plotly-plot",  # Plotly charts
                "[class*='chart']"
            ]
            
            graphs_found = []
            for selector in graph_selectors:
                elements = page.locator(selector).all()
                for i, elem in enumerate(elements):
                    try:
                        if elem.is_visible():
                            elem_id = elem.get_attribute('id') or f"{selector}-{i}"
                            graphs_found.append(elem_id)
                    except:
                        pass
            
            if graphs_found:
                print(f"   ✅ Found {len(graphs_found)} visible graph/chart element(s):")
                for graph_id in graphs_found[:5]:  # Show first 5
                    print(f"      • {graph_id}")
            else:
                print("   ⚠️  No visible graphs found yet")
            
            # Check for Plotly specifically
            plotly_check = page.evaluate("""() => {
                const plots = document.querySelectorAll('.js-plotly-plot');
                return {
                    count: plots.length,
                    visible: Array.from(plots).filter(p => p.offsetParent !== null).length
                };
            }""")
            
            if plotly_check['count'] > 0:
                print(f"   ✅ Found {plotly_check['count']} Plotly chart(s)")
                print(f"   📊 Visible: {plotly_check['visible']}")
            
            # Check for options table
            print("\n📍 Step 7: Checking for options table")
            table_selectors = [
                "#alpaca-options-table",
                "[id*='table']",
                ".dash-table"
            ]
            
            tables_found = []
            for selector in table_selectors:
                elements = page.locator(selector).all()
                for i, elem in enumerate(elements):
                    try:
                        if elem.is_visible():
                            elem_id = elem.get_attribute('id') or f"{selector}-{i}"
                            tables_found.append(elem_id)
                    except:
                        pass
            
            if tables_found:
                print(f"   ✅ Found {len(tables_found)} visible table(s):")
                for table_id in tables_found[:3]:
                    print(f"      • {table_id}")
            else:
                print("   ⚠️  No visible tables found")
            
            # Take screenshot
            print("\n📍 Step 8: Taking screenshot")
            screenshot_path = PROJECT_ROOT / "test_screenshots" / "load_chain_graph_test.png"
            screenshot_path.parent.mkdir(exist_ok=True)
            page.screenshot(path=str(screenshot_path), full_page=True)
            print(f"   ✅ Screenshot saved: {screenshot_path}")
            
            # Check store data
            print("\n📍 Step 9: Checking data store")
            store_data = page.evaluate("""() => {
                const store = document.getElementById('alpaca-options-store');
                if (!store) return { found: false };
                
                // Check window.__alpacaOptionsData
                const windowData = window.__alpacaOptionsData;
                
                return {
                    found: true,
                    hasWindowData: !!windowData,
                    windowDataKeys: windowData ? Object.keys(windowData) : [],
                    ticker: windowData?.ticker,
                    expirations: windowData?.expirations?.length || 0
                };
            }""")
            
            if store_data.get('hasWindowData'):
                print(f"   ✅ Data found in window store")
                print(f"   📊 Ticker: {store_data.get('ticker')}")
                print(f"   📊 Expirations: {store_data.get('expirations', 0)}")
                print(f"   📊 Data keys: {store_data.get('windowDataKeys', [])}")
            else:
                print("   ⚠️  No data in window store")
            
            # Final summary
            print("\n" + "=" * 80)
            print("📊 FINAL SUMMARY")
            print("=" * 80)
            
            success_items = []
            warning_items = []
            
            if status_text and ("✅" in status_text or "Loaded" in status_text):
                success_items.append("✅ Data loaded successfully")
            else:
                warning_items.append("⚠️  Data load status unclear")
            
            if dropdown_info.get('dataOptionsCount', 0) > 0:
                success_items.append("✅ Expiration dropdown populated")
            else:
                warning_items.append("⚠️  Expiration dropdown not populated")
            
            if graphs_found:
                success_items.append(f"✅ {len(graphs_found)} graph(s) rendered")
            else:
                warning_items.append("⚠️  No graphs rendered")
            
            if tables_found:
                success_items.append(f"✅ {len(tables_found)} table(s) rendered")
            else:
                warning_items.append("⚠️  No tables rendered")
            
            if store_data.get('hasWindowData'):
                success_items.append("✅ Data stored in window")
            else:
                warning_items.append("⚠️  No data in window store")
            
            print("\n✅ SUCCESS:")
            for item in success_items:
                print(f"   {item}")
            
            if warning_items:
                print("\n⚠️  WARNINGS:")
                for item in warning_items:
                    print(f"   {item}")
            
            print("\n" + "=" * 80)
            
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
    test_load_chain_and_graph()
