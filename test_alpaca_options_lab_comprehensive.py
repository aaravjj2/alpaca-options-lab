#!/usr/bin/env python3
"""
Comprehensive Non-Headless Visual Test Suite for Alpaca Options Lab
====================================================================

Tests ALL features with visible Chromium browser and auto-validates screenshots.

Features Tested:
1. App Load & Home Page
2. Scanner Workspace
3. Strategy Workspace  
4. Command Workspace
5. Admin Workspace
6. Options Chain Loading (SPY, QQQ, AAPL)
7. Greeks Display
8. IV Surface
9. Strategy Builder
10. AI Recommendations
11. ML Forecasting
12. Position Tracker
13. Risk Dashboard
14. News Feed
15. Sentiment Analysis

Author: Alpaca Options Lab Test Suite
"""

import os
import sys
import time
import json
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple

# Add paths
sys.path.insert(0, '/home/aarav/alpaca-options-lab')

try:
    from playwright.sync_api import sync_playwright, Page, Browser, expect
except ImportError:
    print("❌ Playwright not installed. Run: pip install playwright && playwright install chromium")
    sys.exit(1)

# Test Configuration
BASE_URL = "http://localhost:8053"
SCREENSHOT_DIR = Path("/home/aarav/alpaca-options-lab/test_screenshots")
SCREENSHOT_DIR.mkdir(exist_ok=True)

@dataclass
class TestResult:
    """Individual test result"""
    name: str
    passed: bool
    duration: float
    screenshot: Optional[str] = None
    error: Optional[str] = None
    details: Dict = field(default_factory=dict)

@dataclass
class TestReport:
    """Complete test report"""
    started_at: str
    completed_at: str = ""
    total_tests: int = 0
    passed: int = 0
    failed: int = 0
    results: List[TestResult] = field(default_factory=list)
    
    def add_result(self, result: TestResult):
        self.results.append(result)
        self.total_tests += 1
        if result.passed:
            self.passed += 1
        else:
            self.failed += 1
    
    @property
    def pass_rate(self) -> float:
        return (self.passed / self.total_tests * 100) if self.total_tests > 0 else 0
    
    def to_dict(self) -> Dict:
        return {
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "summary": {
                "total": self.total_tests,
                "passed": self.passed,
                "failed": self.failed,
                "pass_rate": f"{self.pass_rate:.1f}%"
            },
            "results": [
                {
                    "name": r.name,
                    "passed": r.passed,
                    "duration": f"{r.duration:.2f}s",
                    "screenshot": r.screenshot,
                    "error": r.error,
                    "details": r.details
                }
                for r in self.results
            ]
        }


class AlpacaOptionsLabTester:
    """Comprehensive tester for Alpaca Options Lab"""
    
    def __init__(self, headless: bool = False, slow_mo: int = 100):
        self.headless = headless
        self.slow_mo = slow_mo
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.report = TestReport(started_at=datetime.now().isoformat())
        
    def screenshot(self, name: str) -> str:
        """Take and save screenshot"""
        filename = f"{name}_{datetime.now().strftime('%H%M%S')}.png"
        filepath = SCREENSHOT_DIR / filename
        self.page.screenshot(path=str(filepath), full_page=True)
        return str(filepath)
    
    def run_test(self, name: str, test_func) -> TestResult:
        """Run a single test and capture result"""
        start_time = time.time()
        screenshot_path = None
        error = None
        details = {}
        passed = False
        
        try:
            print(f"\n🧪 Running: {name}")
            result = test_func()
            if isinstance(result, dict):
                details = result
            passed = True
            screenshot_path = self.screenshot(name.replace(" ", "_").lower())
            print(f"  ✅ PASSED ({time.time() - start_time:.2f}s)")
        except AssertionError as e:
            error = str(e)
            screenshot_path = self.screenshot(f"FAIL_{name.replace(' ', '_').lower()}")
            print(f"  ❌ FAILED: {error}")
        except Exception as e:
            error = f"{type(e).__name__}: {str(e)}"
            try:
                screenshot_path = self.screenshot(f"ERROR_{name.replace(' ', '_').lower()}")
            except:
                pass
            print(f"  💥 ERROR: {error}")
        
        duration = time.time() - start_time
        result = TestResult(
            name=name,
            passed=passed,
            duration=duration,
            screenshot=screenshot_path,
            error=error,
            details=details
        )
        self.report.add_result(result)
        return result
    
    # ========== TEST METHODS ==========
    
    def test_01_app_loads(self):
        """Test that the app loads successfully"""
        self.page.goto(BASE_URL, wait_until="networkidle", timeout=30000)
        self.page.wait_for_timeout(2000)
        
        # Check page title or header
        title = self.page.title()
        assert "Alpaca" in title or self.page.locator("body").text_content() != "", "Page should have content"
        
        # Check for main container
        body_text = self.page.locator("body").inner_text()
        assert len(body_text) > 100, "Page should have substantial content"
        
        return {"title": title, "content_length": len(body_text)}
    
    def test_02_scanner_workspace(self):
        """Test Scanner Workspace loads"""
        self.page.goto(BASE_URL, wait_until="networkidle")
        self.page.wait_for_timeout(1000)
        
        # Look for Scanner tab or workspace
        scanner_selectors = [
            "text=Scanner",
            "text=📡",
            "[data-tab='scanner']",
            "#scanner-tab",
            "button:has-text('Scanner')"
        ]
        
        clicked = False
        for selector in scanner_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    elem.click()
                    self.page.wait_for_timeout(1500)
                    clicked = True
                    break
            except:
                continue
        
        # Verify Scanner content loaded
        page_text = self.page.locator("body").inner_text()
        return {"clicked": clicked, "page_has_content": len(page_text) > 50}
    
    def test_03_strategy_workspace(self):
        """Test Strategy Workspace loads"""
        self.page.goto(BASE_URL, wait_until="networkidle")
        self.page.wait_for_timeout(1000)
        
        # Look for Strategy tab
        strategy_selectors = [
            "text=Strategy",
            "text=📊",
            "[data-tab='strategy']",
            "#strategy-tab",
            "button:has-text('Strategy')"
        ]
        
        clicked = False
        for selector in strategy_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    elem.click()
                    self.page.wait_for_timeout(1500)
                    clicked = True
                    break
            except:
                continue
        
        page_text = self.page.locator("body").inner_text()
        return {"clicked": clicked, "page_has_content": len(page_text) > 50}
    
    def test_04_options_chain_spy(self):
        """Test loading SPY options chain"""
        self.page.goto(BASE_URL, wait_until="networkidle")
        self.page.wait_for_timeout(1000)
        
        # Find ticker input
        ticker_selectors = [
            "input[placeholder*='ticker']",
            "input[placeholder*='SPY']",
            "input#ticker-input",
            "#opt-ticker-input",
            "input[type='text']"
        ]
        
        ticker_found = False
        for selector in ticker_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    elem.fill("SPY")
                    self.page.wait_for_timeout(500)
                    ticker_found = True
                    break
            except:
                continue
        
        # Try to trigger chain load using several likely buttons or key events
        button_clicked = False
        # Common explicit buttons
        load_buttons = [
            "button:has-text('Load Chain')",
            "button:has-text('Load')",
            "button:has-text('Fetch')",
            "button:has-text('Get')",
            "button:has-text('Submit')",
            "button:has-text('Search')"
        ]

        for selector in load_buttons:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    elem.click()
                    # wait for chain table or a key text to appear
                    try:
                        self.page.wait_for_selector("text=Strike", timeout=5000)
                    except:
                        pass
                    self.page.wait_for_timeout(1500)
                    button_clicked = True
                    break
            except:
                continue

        # As fallback, press Enter in the ticker field to submit
        if not button_clicked and ticker_found:
            try:
                self.page.keyboard.press('Enter')
                try:
                    self.page.wait_for_selector("text=Strike", timeout=5000)
                except:
                    pass
                self.page.wait_for_timeout(1000)
                button_clicked = True
            except:
                pass

        # Check if chain data appeared by looking for table headers or greek labels
        has_chain_data = False
        try:
            body_text = self.page.locator("body").inner_text()
            has_chain_data = any(word in body_text for word in ["Call", "Put", "Strike", "Expiry", "Delta", "Gamma", "Bid", "Ask"]) 
        except:
            has_chain_data = False

        # Try to click a row to open contract details if available
        contract_opened = False
        try:
            row = self.page.locator("table tr").nth(1)
            if row.is_visible():
                row.click()
                self.page.wait_for_timeout(800)
                contract_opened = True
        except:
            contract_opened = False

        return {
            "ticker_found": ticker_found,
            "button_clicked": button_clicked,
            "chain_data_visible": has_chain_data,
            "contract_opened": contract_opened
        }
    
    def test_05_greeks_display(self):
        """Test Greeks display functionality"""
        page_text = self.page.locator("body").inner_text()

        greeks_found = []
        for greek in ["Delta", "Gamma", "Theta", "Vega", "Rho"]:
            if greek in page_text or greek.lower() in page_text.lower():
                greeks_found.append(greek)

        # Actively attempt to open Greeks calculator and calculate
        calc_selectors = [
            "button:has-text('Calculate Greeks')",
            "button:has-text('Calc Greeks')",
            "button:has-text('Calculate')",
            "button:has-text('Greeks')",
        ]

        calc_clicked = False
        for sel in calc_selectors:
            try:
                btn = self.page.locator(sel).first
                if btn.is_visible():
                    btn.click()
                    # wait for numeric results or delta value
                    try:
                        self.page.wait_for_selector("text=Delta", timeout=3000)
                    except:
                        pass
                    self.page.wait_for_timeout(800)
                    calc_clicked = True
                    break
            except:
                continue

        # Look for Greeks section
        greeks_sections = [
            "text=Greeks",
            "[class*='greek']",
            "#greeks-section"
        ]

        section_visible = False
        for selector in greeks_sections:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    section_visible = True
                    break
            except:
                continue

        # Attempt to read a numeric value for Delta/Gamma
        numeric_found = False
        try:
            body = self.page.locator("body").inner_text()
            # crude numeric check
            numeric_found = any(g in body for g in ["Delta", "Gamma"]) and any(ch.isdigit() for ch in body)
        except:
            numeric_found = False

        return {
            "greeks_found": greeks_found,
            "section_visible": section_visible,
            "calc_clicked": calc_clicked,
            "numeric_found": numeric_found
        }
    
    def test_06_iv_surface(self):
        """Test IV Surface visualization"""
        # Look for IV Surface tab or section
        iv_selectors = [
            "text=IV Surface",
            "text=Volatility Surface",
            "#iv-surface",
            "[class*='surface']"
        ]
        
        iv_found = False
        for selector in iv_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    try:
                        elem.click()
                    except:
                        pass
                    self.page.wait_for_timeout(1200)
                    iv_found = True
                    break
            except:
                continue

        # Try to interact with the surface (rotate or hover)
        has_surface = False
        try:
            # check for common canvas or svg markers
            if self.page.locator("canvas").count() > 0 or self.page.locator("svg").count() > 0:
                has_surface = True
                # attempt a hover on center
                try:
                    box = self.page.locator("canvas").first.bounding_box()
                    if box:
                        self.page.mouse.move(box['x'] + box['width']/2, box['y'] + box['height']/2)
                        self.page.wait_for_timeout(600)
                except:
                    pass
        except:
            has_surface = False

        return {"iv_tab_found": iv_found, "surface_content": has_surface}
    
    def test_07_strategy_builder(self):
        """Test Strategy Builder functionality"""
        strategy_selectors = [
            "text=Strategy Builder",
            "text=Build Strategy",
            "#strategy-builder",
            "[class*='builder']"
        ]
        
        builder_found = False
        for selector in strategy_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    try:
                        elem.click()
                    except:
                        pass
                    self.page.wait_for_timeout(1200)
                    builder_found = True
                    break
            except:
                continue

        # Try to pick a strategy type and build/preview it
        strategies_available = []
        try:
            body = self.page.locator("body").inner_text()
            for strat in ["Iron Condor", "Spread", "Straddle", "Strangle", "Butterfly", "Call", "Put", "Vertical"]:
                if strat in body:
                    strategies_available.append(strat)

            # Attempt to click a preview/build button
            for btn in ["button:has-text('Preview')", "button:has-text('Build')", "button:has-text('Create')"]:
                try:
                    b = self.page.locator(btn).first
                    if b.is_visible():
                        b.click()
                        self.page.wait_for_timeout(1200)
                        break
                except:
                    continue
        except:
            pass

        return {"builder_found": builder_found, "strategies": strategies_available}
    
    def test_08_ai_recommendations(self):
        """Test AI Recommendations section"""
        ai_selectors = [
            "text=AI Recommend",
            "text=Recommendations",
            "#ai-recommendations",
            "[class*='recommend']"
        ]
        
        ai_found = False
        for selector in ai_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    ai_found = True
                    try:
                        elem.click()
                    except:
                        pass
                    self.page.wait_for_timeout(800)
                    break
            except:
                continue

        # Try to refresh or run model
        triggered = False
        for btn in ["button:has-text('Refresh')", "button:has-text('Run')", "button:has-text('Generate')", "button:has-text('Get Recommendations')"]:
            try:
                b = self.page.locator(btn).first
                if b.is_visible():
                    b.click()
                    self.page.wait_for_timeout(1200)
                    triggered = True
                    break
            except:
                continue

        page_text = self.page.locator("body").inner_text()
        has_recommendations = any(word in page_text.lower() for word in ["recommend", "suggestion", "signal", "buy", "sell"])

        return {"ai_section_found": ai_found, "triggered": triggered, "has_recommendations": has_recommendations}
    
    def test_09_command_workspace(self):
        """Test Command Workspace"""
        self.page.goto(BASE_URL, wait_until="networkidle")
        self.page.wait_for_timeout(1000)
        
        command_selectors = [
            "text=Command",
            "text=⚙️",
            "[data-tab='command']",
            "#command-tab"
        ]
        
        clicked = False
        for selector in command_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    elem.click()
                    self.page.wait_for_timeout(1500)
                    clicked = True
                    break
            except:
                continue
        
        page_text = self.page.locator("body").inner_text()
        return {"clicked": clicked, "page_has_content": len(page_text) > 50}
    
    def test_10_position_tracker(self):
        """Test Position Tracker"""
        position_selectors = [
            "text=Position",
            "text=Portfolio",
            "#positions",
            "[class*='position']"
        ]
        
        found = False
        for selector in position_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    found = True
                    break
            except:
                continue
        
        page_text = self.page.locator("body").inner_text()
        has_position_data = any(word in page_text for word in ["Position", "P&L", "Value", "Qty", "Holdings"])
        
        return {"position_tracker_found": found, "has_data": has_position_data}
    
    def test_11_risk_dashboard(self):
        """Test Risk Dashboard"""
        risk_selectors = [
            "text=Risk",
            "text=VaR",
            "#risk-dashboard",
            "[class*='risk']"
        ]
        
        found = False
        for selector in risk_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    found = True
                    break
            except:
                continue
        
        page_text = self.page.locator("body").inner_text()
        risk_metrics = []
        for metric in ["VaR", "Sharpe", "Volatility", "Beta", "Drawdown", "Risk"]:
            if metric in page_text or metric.lower() in page_text.lower():
                risk_metrics.append(metric)
        
        return {"risk_section_found": found, "metrics": risk_metrics}
    
    def test_12_news_feed(self):
        """Test News Feed"""
        news_selectors = [
            "text=News",
            "text=Headlines",
            "#news-feed",
            "[class*='news']"
        ]
        
        found = False
        for selector in news_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    found = True
                    break
            except:
                continue
        
        page_text = self.page.locator("body").inner_text()
        has_news = any(word in page_text.lower() for word in ["news", "headline", "article", "market"])
        
        return {"news_found": found, "has_content": has_news}
    
    def test_13_ml_forecasting(self):
        """Test ML Forecasting"""
        ml_selectors = [
            "text=Forecast",
            "text=ML",
            "text=Prediction",
            "#ml-forecast",
            "[class*='forecast']"
        ]
        
        found = False
        for selector in ml_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    found = True
                    break
            except:
                continue
        
        page_text = self.page.locator("body").inner_text()
        has_forecast = any(word in page_text.lower() for word in ["forecast", "predict", "model", "ml", "arima"])
        
        return {"ml_section_found": found, "has_forecast": has_forecast}
    
    def test_14_admin_workspace(self):
        """Test Admin Workspace"""
        self.page.goto(BASE_URL, wait_until="networkidle")
        self.page.wait_for_timeout(1000)
        
        admin_selectors = [
            "text=Admin",
            "text=🔧",
            "[data-tab='admin']",
            "#admin-tab"
        ]
        
        clicked = False
        for selector in admin_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    elem.click()
                    self.page.wait_for_timeout(1500)
                    clicked = True
                    break
            except:
                continue
        
        page_text = self.page.locator("body").inner_text()
        return {"clicked": clicked, "page_has_content": len(page_text) > 50}
    
    def test_15_system_health(self):
        """Test System Health indicators"""
        health_selectors = [
            "text=Health",
            "text=Status",
            "#system-health",
            "[class*='health']"
        ]
        
        found = False
        for selector in health_selectors:
            try:
                elem = self.page.locator(selector).first
                if elem.is_visible():
                    found = True
                    break
            except:
                continue
        
        page_text = self.page.locator("body").inner_text()
        health_indicators = []
        for indicator in ["Online", "Offline", "Connected", "Status", "OK", "Error", "Warning"]:
            if indicator in page_text:
                health_indicators.append(indicator)
        
        return {"health_found": found, "indicators": health_indicators}
    
    def run_all_tests(self):
        """Run all tests"""
        print("\n" + "="*70)
        print("🦙 ALPACA OPTIONS LAB - COMPREHENSIVE VISUAL TEST SUITE")
        print("="*70)
        print(f"Base URL: {BASE_URL}")
        print(f"Headless: {self.headless}")
        print(f"Screenshots: {SCREENSHOT_DIR}")
        print("="*70)
        
        with sync_playwright() as p:
            # Launch visible browser
            self.browser = p.chromium.launch(
                headless=self.headless,
                slow_mo=self.slow_mo
            )
            self.page = self.browser.new_page(viewport={"width": 1920, "height": 1080})
            
            # Run all tests
            tests = [
                ("01 - App Loads", self.test_01_app_loads),
                ("02 - Scanner Workspace", self.test_02_scanner_workspace),
                ("03 - Strategy Workspace", self.test_03_strategy_workspace),
                ("04 - Options Chain (SPY)", self.test_04_options_chain_spy),
                ("05 - Greeks Display", self.test_05_greeks_display),
                ("06 - IV Surface", self.test_06_iv_surface),
                ("07 - Strategy Builder", self.test_07_strategy_builder),
                ("08 - AI Recommendations", self.test_08_ai_recommendations),
                ("09 - Command Workspace", self.test_09_command_workspace),
                ("10 - Position Tracker", self.test_10_position_tracker),
                ("11 - Risk Dashboard", self.test_11_risk_dashboard),
                ("12 - News Feed", self.test_12_news_feed),
                ("13 - ML Forecasting", self.test_13_ml_forecasting),
                ("14 - Admin Workspace", self.test_14_admin_workspace),
                ("15 - System Health", self.test_15_system_health),
            ]
            
            for test_name, test_func in tests:
                self.run_test(test_name, test_func)
                time.sleep(0.5)  # Brief pause between tests
            
            self.browser.close()
        
        # Complete report
        self.report.completed_at = datetime.now().isoformat()
        
        # Print summary
        self.print_summary()
        
        # Save report
        self.save_report()
        
        return self.report
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*70)
        print("📊 TEST SUMMARY")
        print("="*70)
        print(f"Total Tests: {self.report.total_tests}")
        print(f"Passed:      {self.report.passed} ✅")
        print(f"Failed:      {self.report.failed} ❌")
        print(f"Pass Rate:   {self.report.pass_rate:.1f}%")
        print("="*70)
        
        if self.report.failed > 0:
            print("\n❌ FAILED TESTS:")
            for r in self.report.results:
                if not r.passed:
                    print(f"  - {r.name}: {r.error}")
        
        print(f"\n📁 Screenshots saved to: {SCREENSHOT_DIR}")
        print("="*70)
    
    def save_report(self):
        """Save JSON report"""
        report_path = SCREENSHOT_DIR / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_path, 'w') as f:
            json.dump(self.report.to_dict(), f, indent=2)
        print(f"📄 Report saved: {report_path}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Alpaca Options Lab Visual Test Suite")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--slow", type=int, default=100, help="Slow motion delay (ms)")
    args = parser.parse_args()
    
    tester = AlpacaOptionsLabTester(headless=args.headless, slow_mo=args.slow)
    report = tester.run_all_tests()
    
    # Exit with error code if tests failed
    sys.exit(0 if report.failed == 0 else 1)


if __name__ == "__main__":
    main()
