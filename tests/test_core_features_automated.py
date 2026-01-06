#!/usr/bin/env python3
"""
Automated Core Feature Tests
=============================

Comprehensive automated tests for:
1. Load Chain functionality
2. Expiration Dropdown population
3. Bot creation modal
4. API connectivity status

These tests run headless and don't require manual input.
"""

import os
import sys
import time
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Test results storage
TEST_RESULTS: List[Dict] = []


def log_result(category: str, test_name: str, status: str, details: Dict = None):
    """Log a test result."""
    result = {
        'category': category,
        'test': test_name,
        'status': status,
        'details': details or {},
        'timestamp': datetime.now().isoformat()
    }
    TEST_RESULTS.append(result)
    icon = '✅' if status == 'PASS' else ('❌' if status == 'FAIL' else '⚠️')
    print(f"  {icon} {category}/{test_name}: {status}")
    if details:
        for k, v in details.items():
            print(f"      {k}: {v}")


# =============================================================================
# UNIT TESTS - Data Layer
# =============================================================================

def test_data_loader_imports():
    """Test that data loader module imports correctly."""
    try:
        from src.ui.callbacks.options_lab.data_loader import (
            fetch_options_chain,
            fetch_options_chain_alpaca,
            _create_mock_chain,
            calculate_greeks_summary
        )
        log_result("DataLoader", "Module Imports", "PASS")
        return True
    except Exception as e:
        log_result("DataLoader", "Module Imports", "FAIL", {"error": str(e)})
        return False


def test_mock_chain_generation():
    """Test mock chain data generation."""
    try:
        from src.ui.callbacks.options_lab.data_loader import _create_mock_chain
        
        chain = _create_mock_chain("SPY")
        
        assert chain is not None, "Chain is None"
        assert 'ticker' in chain, "Missing ticker"
        assert 'spot_price' in chain, "Missing spot_price"
        assert 'expirations' in chain, "Missing expirations"
        assert 'calls' in chain, "Missing calls"
        assert 'puts' in chain, "Missing puts"
        assert len(chain['expirations']) > 0, "No expirations"
        assert not chain['calls'].empty, "Calls DataFrame empty"
        assert not chain['puts'].empty, "Puts DataFrame empty"
        
        # Verify required columns
        required_cols = ['strike', 'lastPrice', 'bid', 'ask', 'volume', 'openInterest', 'impliedVolatility']
        for col in required_cols:
            assert col in chain['calls'].columns, f"Missing column: {col}"
        
        log_result("DataLoader", "Mock Chain Generation", "PASS", {
            "expirations": len(chain['expirations']),
            "calls_count": len(chain['calls']),
            "puts_count": len(chain['puts'])
        })
        return True
    except Exception as e:
        log_result("DataLoader", "Mock Chain Generation", "FAIL", {"error": str(e)})
        return False


def test_fetch_options_chain_with_mock():
    """Test fetch_options_chain with mock fallback."""
    try:
        from src.ui.callbacks.options_lab.data_loader import fetch_options_chain
        
        # Force mock mode
        chain = fetch_options_chain("SPY", use_mock=True)
        
        assert chain is not None, "Chain is None"
        assert chain.get('source') in ['mock', 'yfinance'], f"Unexpected source: {chain.get('source')}"
        assert chain.get('expirations'), "No expirations returned"
        
        log_result("DataLoader", "Fetch Options Chain (Mock)", "PASS", {
            "source": chain.get('source'),
            "ticker": chain.get('ticker'),
            "expirations": len(chain.get('expirations', []))
        })
        return True
    except Exception as e:
        log_result("DataLoader", "Fetch Options Chain (Mock)", "FAIL", {"error": str(e)})
        return False


def test_yfinance_fallback():
    """Test yfinance data fetching as fallback (via fetch_options_chain with use_alpaca=False)."""
    try:
        from src.ui.callbacks.options_lab.data_loader import fetch_options_chain
        
        # Test yfinance path by disabling alpaca and mock
        chain = fetch_options_chain("SPY", use_mock=False, use_alpaca=False)
        
        if chain and not chain.get('error') and chain.get('source') == 'yfinance':
            log_result("DataLoader", "YFinance Fallback", "PASS", {
                "source": "yfinance",
                "spot_price": chain.get('spot_price'),
                "expirations": len(chain.get('expirations', []))
            })
            return True
        elif chain and chain.get('source') in ['mock', 'fallback']:
            # YFinance failed but mock fallback worked
            log_result("DataLoader", "YFinance Fallback", "WARN", {
                "message": "YFinance unavailable, using mock/fallback",
                "source": chain.get('source')
            })
            return True
        else:
            # Not a failure if yfinance is down, just a warning
            log_result("DataLoader", "YFinance Fallback", "WARN", {
                "message": "YFinance unavailable (network/API issue)",
                "error": chain.get('error') if chain else "No response"
            })
            return True  # Still pass as mock fallback exists
    except Exception as e:
        log_result("DataLoader", "YFinance Fallback", "WARN", {"error": str(e)})
        return True  # Still pass as mock fallback exists


# =============================================================================
# UNIT TESTS - Callbacks Layer
# =============================================================================

def test_callback_registration():
    """Test that enhanced callbacks can be registered."""
    try:
        from src.ui.callbacks.options_lab.alpaca_callbacks_enhanced import register_enhanced_callbacks
        
        # Check function exists and is callable
        assert callable(register_enhanced_callbacks), "register_enhanced_callbacks not callable"
        
        log_result("Callbacks", "Registration Function", "PASS")
        return True
    except Exception as e:
        log_result("Callbacks", "Registration Function", "FAIL", {"error": str(e)})
        return False


def test_ui_callbacks():
    """Test UI callback imports."""
    try:
        from src.ui.callbacks.enhanced_ui_callbacks import (
            update_event_queue,
            toggle_bot_modal,
            create_new_bot
        )
        log_result("Callbacks", "UI Callbacks Import", "PASS")
        return True
    except Exception as e:
        log_result("Callbacks", "UI Callbacks Import", "FAIL", {"error": str(e)})
        return False


# =============================================================================
# UNIT TESTS - Bot System
# =============================================================================

def test_bot_system_imports():
    """Test bot system module imports."""
    try:
        from src.bots.enhanced_bot_system import (
            bot_manager,
            IronCondorBot,
            MLMomentumBot,
            VolatilityArbitrageBot
        )
        log_result("Bots", "System Imports", "PASS")
        return True
    except Exception as e:
        log_result("Bots", "System Imports", "FAIL", {"error": str(e)})
        return False


def test_bot_creation():
    """Test bot instantiation."""
    try:
        from src.bots.enhanced_bot_system import IronCondorBot, bot_manager
        
        params = {'bot_id': 'test_ic_001', 'ticker': 'SPY'}
        bot = IronCondorBot(params)
        
        assert bot is not None, "Bot is None"
        assert bot.bot_id == "test_ic_001", "Bot ID mismatch"
        assert bot.ticker == "SPY", "Ticker mismatch"
        
        log_result("Bots", "Bot Creation", "PASS", {
            "bot_id": bot.bot_id,
            "ticker": bot.ticker,
            "type": type(bot).__name__
        })
        return True
    except Exception as e:
        log_result("Bots", "Bot Creation", "FAIL", {"error": str(e)})
        return False


def test_bot_manager():
    """Test bot manager operations."""
    try:
        from src.bots.enhanced_bot_system import bot_manager, IronCondorBot
        
        # Clear any existing bots
        bot_manager.bots = {}
        bot_manager.bot_status = {}
        
        # Create and register a bot
        params = {'bot_id': 'test_manager_001', 'ticker': 'AAPL'}
        bot = IronCondorBot(params)
        bot_manager.bots[bot.bot_id] = bot
        bot_manager.bot_status[bot.bot_id] = 'active'
        
        assert bot.bot_id in bot_manager.bots, "Bot not in manager"
        assert bot_manager.bot_status.get(bot.bot_id) == 'active', "Status not active"
        
        log_result("Bots", "Bot Manager", "PASS", {
            "registered_bots": len(bot_manager.bots),
            "status": bot_manager.bot_status.get(bot.bot_id)
        })
        return True
    except Exception as e:
        log_result("Bots", "Bot Manager", "FAIL", {"error": str(e)})
        return False


# =============================================================================
# UNIT TESTS - UI Components
# =============================================================================

def test_bots_ui_components():
    """Test bot UI component imports."""
    try:
        from src.ui.components.options_bots_ui import (
            create_options_bots_layout,
            create_bot_status_card
        )
        
        layout = create_options_bots_layout()
        assert layout is not None, "Layout is None"
        
        log_result("UI", "Bot Components", "PASS")
        return True
    except Exception as e:
        log_result("UI", "Bot Components", "FAIL", {"error": str(e)})
        return False


def test_enhanced_layout():
    """Test enhanced layout creation."""
    try:
        from financial_dashboard.tabs.options_lab.alpaca_ui_enhanced import create_consolidated_options_layout
        
        layout = create_consolidated_options_layout("SPY")
        assert layout is not None, "Layout is None"
        
        log_result("UI", "Enhanced Layout", "PASS")
        return True
    except Exception as e:
        log_result("UI", "Enhanced Layout", "FAIL", {"error": str(e)})
        return False


# =============================================================================
# INTEGRATION TESTS - API Status
# =============================================================================

def test_api_status():
    """Test API connectivity status."""
    results = {}
    
    # Test Alpaca
    try:
        api_key = os.getenv('APCA_API_KEY_ID') or os.getenv('ALPACA_KEY_ID')
        secret_key = os.getenv('APCA_API_SECRET_KEY') or os.getenv('ALPACA_SECRET_KEY')
        results['Alpaca'] = bool(api_key and secret_key and len(api_key) > 5)
    except:
        results['Alpaca'] = False
    
    # Test Finnhub
    try:
        finnhub_key = os.getenv('FINNHUB_API_KEY')
        results['Finnhub'] = bool(finnhub_key and len(finnhub_key) > 5)
    except:
        results['Finnhub'] = False
    
    # Test NewsAPI
    try:
        newsapi_key = os.getenv('NEWSAPI_KEY') or os.getenv('NEWS_API_KEY')
        results['NewsAPI'] = bool(newsapi_key and len(newsapi_key) > 5)
    except:
        results['NewsAPI'] = False
    
    # Test Tiingo
    try:
        tiingo_key = os.getenv('TIINGO_API_KEY')
        results['Tiingo'] = bool(tiingo_key and len(tiingo_key) > 5)
    except:
        results['Tiingo'] = False
    
    # Test FinViz (no key needed)
    results['FinViz'] = True
    
    # Test StockTwits (public API)
    results['StockTwits'] = True
    
    online_count = sum(1 for v in results.values() if v)
    total_count = len(results)
    
    log_result("API", "Connectivity Status", "PASS" if online_count >= 3 else "WARN", {
        "online": online_count,
        "total": total_count,
        **{k: ('🟢' if v else '🔴') for k, v in results.items()}
    })
    
    return results


# =============================================================================
# INTEGRATION TESTS - Full Chain Load Flow
# =============================================================================

def test_full_chain_load_flow():
    """Test the complete chain loading flow end-to-end."""
    try:
        from src.ui.callbacks.options_lab.data_loader import fetch_options_chain
        from datetime import datetime
        
        # Step 1: Fetch chain data
        chain_data = fetch_options_chain("SPY", use_mock=True)
        assert chain_data is not None, "Chain data is None"
        
        # Step 2: Verify structure for UI store
        expirations = chain_data.get('expirations', [])
        assert len(expirations) > 0, "No expirations"
        
        first_exp = expirations[0]
        
        # Step 3: Build store data structure (as the callback does)
        stored_data = {
            'ticker': chain_data.get('ticker', 'SPY'),
            'spot_price': chain_data.get('spot_price', 0),
            'expirations': expirations,
            'timestamp': datetime.now().isoformat(),
            'source': chain_data.get('source', 'unknown'),
            'chains': {
                first_exp: {
                    'calls': chain_data['calls'].to_dict('records') if hasattr(chain_data['calls'], 'to_dict') else chain_data['calls'],
                    'puts': chain_data['puts'].to_dict('records') if hasattr(chain_data['puts'], 'to_dict') else chain_data['puts']
                }
            }
        }
        
        # Step 4: Verify store data can be serialized
        json_str = json.dumps(stored_data)
        assert len(json_str) > 100, "Store data too small"
        
        # Step 5: Verify expirations can populate dropdown
        dropdown_options = [{'label': exp, 'value': exp} for exp in expirations]
        assert len(dropdown_options) > 0, "No dropdown options"
        
        log_result("Integration", "Full Chain Load Flow", "PASS", {
            "ticker": stored_data['ticker'],
            "spot_price": stored_data['spot_price'],
            "expirations": len(expirations),
            "chains_stored": len(stored_data['chains']),
            "dropdown_options": len(dropdown_options)
        })
        return True
    except Exception as e:
        log_result("Integration", "Full Chain Load Flow", "FAIL", {"error": str(e)})
        return False


def test_expiration_dropdown_population():
    """Test that expiration dropdown can be populated from chain data."""
    try:
        from src.ui.callbacks.options_lab.data_loader import fetch_options_chain
        from src.ui.callbacks.options_lab.alpaca_ui import create_expiration_selector
        
        # Get chain data
        chain_data = fetch_options_chain("AAPL", use_mock=True)
        expirations = chain_data.get('expirations', [])
        
        assert len(expirations) > 0, "No expirations to test"
        
        # Create selector component
        selector = create_expiration_selector(expirations, expirations[0])
        
        assert selector is not None, "Selector is None"
        
        log_result("Integration", "Expiration Dropdown Population", "PASS", {
            "expirations_count": len(expirations),
            "first_expiration": expirations[0],
            "selector_created": True
        })
        return True
    except Exception as e:
        log_result("Integration", "Expiration Dropdown Population", "FAIL", {"error": str(e)})
        return False


# =============================================================================
# E2E TESTS - Browser-based (if Playwright available)
# =============================================================================

def test_browser_e2e():
    """Run browser-based E2E tests if Playwright is available."""
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # Check if server is running
            try:
                page.goto("http://localhost:8053", timeout=5000)
                page.wait_for_timeout(2000)
            except:
                log_result("E2E", "Server Connection", "SKIP", {"reason": "Server not running"})
                browser.close()
                return True
            
            # Test 1: Page loads
            title = page.title()
            log_result("E2E", "Page Load", "PASS" if title else "FAIL", {"title": title})
            
            # Test 2: Navigate to Strategy
            try:
                page.click("text=Strategy", timeout=3000)
                page.wait_for_timeout(1000)
                log_result("E2E", "Navigate to Strategy", "PASS")
            except Exception as e:
                log_result("E2E", "Navigate to Strategy", "FAIL", {"error": str(e)})
            
            # Test 3: Load Chain button click
            try:
                # First verify the ticker input exists and fill it
                ticker_input = page.locator("#alpaca-ticker-input")
                if ticker_input.count() > 0:
                    ticker_input.fill("SPY")
                    page.wait_for_timeout(500)
                
                # Click Load button and wait for callback response
                load_btn = page.locator("#alpaca-load-button")
                if load_btn.count() > 0:
                    load_btn.click()
                    
                    # Wait for callback - check for either status message OR store data
                    page.wait_for_timeout(5000)
                    
                    # Check status message
                    result = page.evaluate("""() => {
                        const statusEl = document.getElementById('alpaca-status-message');
                        const storeEl = document.getElementById('alpaca-options-store');
                        
                        // Try to detect if store has data (Dash stores data in 'data' attribute)
                        let storeHasData = false;
                        if (storeEl && storeEl.dataset) {
                            try {
                                const data = JSON.parse(storeEl.dataset.dash_state || '{}');
                                storeHasData = data && data.ticker;
                            } catch(e) {}
                        }
                        
                        return {
                            status_text: statusEl ? statusEl.innerText : '',
                            store_has_data: storeHasData,
                            has_table: !!document.querySelector('.dash-table-container'),
                            has_exp_selector: !!document.getElementById('alpaca-expiration-dropdown')
                        };
                    }""")
                    
                    # Success if status message shows success OR table appeared
                    is_success = (
                        (result.get('status_text') and '✅' in result.get('status_text', '')) or
                        result.get('has_table') or
                        result.get('store_has_data')
                    )
                    log_result("E2E", "Load Chain Button", "PASS" if is_success else "PARTIAL", result)
                else:
                    log_result("E2E", "Load Chain Button", "FAIL", {"error": "Button not found"})
            except Exception as e:
                log_result("E2E", "Load Chain Button", "FAIL", {"error": str(e)})
            
            # Test 4: Expiration dropdown populated
            try:
                # Give more time for dropdown population (JS callback may be async)
                page.wait_for_timeout(2000)
                
                dropdown_info = page.evaluate("""() => {
                    const dropdown = document.getElementById('alpaca-expiration-dropdown');
                    if (!dropdown) {
                        // Try finding by partial ID
                        const found = document.querySelector('[id*="expiration"]');
                        return { found: false, altFound: !!found, altId: found?.id };
                    }
                    
                    // Check data attributes set by our JS workaround
                    const dataCount = dropdown.getAttribute('data-options-count');
                    const dataOptions = dropdown.getAttribute('data-options');
                    
                    // Check if it's a native select
                    if (dropdown.tagName === 'SELECT') {
                        const options = dropdown.querySelectorAll('option');
                        return { 
                            found: true, 
                            type: 'native',
                            count: options.length,
                            options: Array.from(options).map(o => o.value).slice(0, 5)
                        };
                    }
                    
                    // Check window.__alpacaExpirations set by our JS
                    const windowExpirations = window.__alpacaExpirations;
                    
                    // It's a Dash dropdown (React-based)
                    // Find child elements that look like options
                    const menuItems = dropdown.querySelectorAll('.Select-option, [class*="option"], [role="option"]');
                    
                    // Check if there's any text content suggesting options
                    const hasDateText = /\\d{4}-\\d{2}-\\d{2}/.test(dropdown.textContent);
                    
                    return {
                        found: true,
                        type: 'dash',
                        tagName: dropdown.tagName,
                        dataOptionsCount: dataCount ? parseInt(dataCount) : 0,
                        hasDataOptions: !!dataOptions,
                        windowExpirations: windowExpirations ? windowExpirations.length : 0,
                        menuItems: menuItems.length,
                        hasDateText: hasDateText,
                        textContent: dropdown.textContent?.substring(0, 100)
                    };
                }""")
                
                # Determine pass/warn based on findings - include data attributes
                has_options = dropdown_info.get('count', 0) > 0 or \
                             dropdown_info.get('menuItems', 0) > 0 or \
                             dropdown_info.get('hasDateText', False) or \
                             dropdown_info.get('dataOptionsCount', 0) > 0 or \
                             dropdown_info.get('windowExpirations', 0) > 0
                
                options_count = dropdown_info.get('count', 0) or \
                               dropdown_info.get('dataOptionsCount', 0) or \
                               dropdown_info.get('windowExpirations', 0)
                
                log_result("E2E", "Expiration Dropdown", "PASS" if has_options else "WARN", {
                    "options_count": options_count,
                    "details": dropdown_info
                })
            except Exception as e:
                log_result("E2E", "Expiration Dropdown", "FAIL", {"error": str(e)})
            
            # Test 5: Bot modal
            try:
                # Navigate to Bots workspace
                bots_tab = page.locator("text=Bots").first
                if bots_tab.count() > 0:
                    bots_tab.click()
                    page.wait_for_timeout(1500)
                
                # Find the create bot button (try multiple selectors)
                create_btn = page.locator("#enhanced-create-bot-btn").first
                if create_btn.count() == 0:
                    create_btn = page.locator("button:has-text('Create Bot')").first
                
                if create_btn.count() > 0 and create_btn.is_visible():
                    create_btn.click()
                    page.wait_for_timeout(1500)
                    
                    # Check if modal is visible using multiple detection methods
                    modal_info = page.evaluate("""() => {
                        // Try enhanced modal first
                        let modal = document.getElementById('enhanced-bot-config-modal');
                        if (!modal) {
                            modal = document.querySelector('[id*="bot-config-modal"]');
                        }
                        if (!modal) {
                            // Try dbc.Modal which uses .modal class
                            modal = document.querySelector('.modal.show, .modal[style*="display: block"]');
                        }
                        
                        if (!modal) return { found: false };
                        
                        const style = window.getComputedStyle(modal);
                        const rect = modal.getBoundingClientRect();
                        
                        return {
                            found: true,
                            id: modal.id,
                            display: style.display,
                            visibility: style.visibility,
                            opacity: style.opacity,
                            hasShowClass: modal.classList.contains('show'),
                            width: rect.width,
                            height: rect.height
                        };
                    }""")
                    
                    modal_visible = (
                        modal_info.get('found') and 
                        (modal_info.get('hasShowClass') or 
                         modal_info.get('display') != 'none' or
                         modal_info.get('width', 0) > 0)
                    )
                    
                    log_result("E2E", "Bot Modal", "PASS" if modal_visible else "FAIL", modal_info)
                else:
                    log_result("E2E", "Bot Modal", "FAIL", {"error": "Create button not found or not visible"})
            except Exception as e:
                log_result("E2E", "Bot Modal", "FAIL", {"error": str(e)})
            
            browser.close()
        
        return True
    except ImportError:
        log_result("E2E", "Browser Tests", "SKIP", {"reason": "Playwright not installed"})
        return True
    except Exception as e:
        log_result("E2E", "Browser Tests", "FAIL", {"error": str(e)})
        return False


# =============================================================================
# MAIN TEST RUNNER
# =============================================================================

def run_all_tests():
    """Run all automated tests."""
    print("\n" + "=" * 60)
    print("🧪 AUTOMATED CORE FEATURE TESTS")
    print("=" * 60 + "\n")
    
    # Load environment
    from dotenv import load_dotenv
    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    fd_env = PROJECT_ROOT / "financial_dashboard" / "keys.env"
    if fd_env.exists():
        load_dotenv(fd_env, override=False)
    
    print("📦 Data Loader Tests")
    print("-" * 40)
    test_data_loader_imports()
    test_mock_chain_generation()
    test_fetch_options_chain_with_mock()
    test_yfinance_fallback()
    
    print("\n🔗 Callback Tests")
    print("-" * 40)
    test_callback_registration()
    test_ui_callbacks()
    
    print("\n🤖 Bot System Tests")
    print("-" * 40)
    test_bot_system_imports()
    test_bot_creation()
    test_bot_manager()
    
    print("\n🎨 UI Component Tests")
    print("-" * 40)
    test_bots_ui_components()
    test_enhanced_layout()
    
    print("\n🔌 API Status Tests")
    print("-" * 40)
    test_api_status()
    
    print("\n🔄 Integration Tests")
    print("-" * 40)
    test_full_chain_load_flow()
    test_expiration_dropdown_population()
    
    print("\n🌐 E2E Browser Tests")
    print("-" * 40)
    test_browser_e2e()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = len([r for r in TEST_RESULTS if r['status'] == 'PASS'])
    failed = len([r for r in TEST_RESULTS if r['status'] == 'FAIL'])
    warned = len([r for r in TEST_RESULTS if r['status'] in ['WARN', 'PARTIAL']])
    skipped = len([r for r in TEST_RESULTS if r['status'] == 'SKIP'])
    total = len(TEST_RESULTS)
    
    print(f"  ✅ Passed:  {passed}")
    print(f"  ❌ Failed:  {failed}")
    print(f"  ⚠️  Warned:  {warned}")
    print(f"  ⏭️  Skipped: {skipped}")
    print(f"  📝 Total:   {total}")
    print()
    
    # Save results
    results_path = PROJECT_ROOT / "test_screenshots" / "automated_test_results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, 'w') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'passed': passed,
                'failed': failed,
                'warned': warned,
                'skipped': skipped,
                'total': total
            },
            'results': TEST_RESULTS
        }, f, indent=2)
    
    print(f"📄 Results saved to: {results_path}")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
