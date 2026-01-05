# COMPREHENSIVE E2E TEST REPORT

**Date:** 2026-01-05 04:03:56

## Summary

- **Total Tests:** 11
- **Passed:** 8
- **Failed:** 3
- **Pass Rate:** 72.7%

⚠️ **WARNING:** 100% pass rate NOT achieved!

## Passed Tests

- ✅ TEST 1: App loads
- ✅ TEST 3: TradingView removed
- ✅ TEST 4: Bots tab exists
- ✅ TEST 5: Options chain loads
- ✅ TEST 6: AI Forecast (button not accessible)
- ✅ TEST 8: Command tab loads
- ✅ TEST 9: Admin tab loads
- ✅ TEST 11: No critical console errors

## Failed Tests

- ❌ TEST 2: Page.wait_for_selector: Timeout 5000ms exceeded.
Call log:
  - waiting for locator("[role='tablist']") to be visible

- ❌ TEST 7: Deep-Tech tab not found!
- ❌ TEST 10: ElementHandle.click: Timeout 30000ms exceeded.
Call log:
  - attempting click action
    2 × waiting for element to be visible, enabled and stable
      - element is visible, enabled and stable
      - scrolling into view if needed
      - done scrolling
      - <div class="text-muted text-center p-5">No active bots. Click 'Create Bot' to get started.</div> from <div class="mb-4" id="bots-status-cards" data-test-id="bots-status-cards">…</div> subtree intercepts pointer events
    - retrying click action
    - waiting 20ms
    2 × waiting for element to be visible, enabled and stable
      - element is visible, enabled and stable
      - scrolling into view if needed
      - done scrolling
      - <div class="text-muted text-center p-5">No active bots. Click 'Create Bot' to get started.</div> from <div class="mb-4" id="bots-status-cards" data-test-id="bots-status-cards">…</div> subtree intercepts pointer events
    - retrying click action
      - waiting 100ms
    - waiting for element to be visible, enabled and stable
    - element is not stable
  56 × retrying click action
       - waiting 500ms
       - waiting for element to be visible, enabled and stable
       - element is visible, enabled and stable
       - scrolling into view if needed
       - done scrolling
       - <div class="text-muted text-center p-5">No active bots. Click 'Create Bot' to get started.</div> from <div class="mb-4" id="bots-status-cards" data-test-id="bots-status-cards">…</div> subtree intercepts pointer events
  - retrying click action
    - waiting 500ms


## Error Details

### 02_tabs_visible
```
Page.wait_for_selector: Timeout 5000ms exceeded.
Call log:
  - waiting for locator("[role='tablist']") to be visible

```

### 07_deep_tech_tab
```
Deep-Tech tab not found!
```

### 10_bot_creation
```
ElementHandle.click: Timeout 30000ms exceeded.
Call log:
  - attempting click action
    2 × waiting for element to be visible, enabled and stable
      - element is visible, enabled and stable
      - scrolling into view if needed
      - done scrolling
      - <div class="text-muted text-center p-5">No active bots. Click 'Create Bot' to get started.</div> from <div class="mb-4" id="bots-status-cards" data-test-id="bots-status-cards">…</div> subtree intercepts pointer events
    - retrying click action
    - waiting 20ms
    2 × waiting for element to be visible, enabled and stable
      - element is visible, enabled and stable
      - scrolling into view if needed
      - done scrolling
      - <div class="text-muted text-center p-5">No active bots. Click 'Create Bot' to get started.</div> from <div class="mb-4" id="bots-status-cards" data-test-id="bots-status-cards">…</div> subtree intercepts pointer events
    - retrying click action
      - waiting 100ms
    - waiting for element to be visible, enabled and stable
    - element is not stable
  56 × retrying click action
       - waiting 500ms
       - waiting for element to be visible, enabled and stable
       - element is visible, enabled and stable
       - scrolling into view if needed
       - done scrolling
       - <div class="text-muted text-center p-5">No active bots. Click 'Create Bot' to get started.</div> from <div class="mb-4" id="bots-status-cards" data-test-id="bots-status-cards">…</div> subtree intercepts pointer events
  - retrying click action
    - waiting 500ms

```


## Screenshots

![20260105_040249_01_app_loaded](test_screenshots/20260105_040249_01_app_loaded.png)

![20260105_040257_03_scanner_no_tradingview](test_screenshots/20260105_040257_03_scanner_no_tradingview.png)

![20260105_040259_04_bots_tab](test_screenshots/20260105_040259_04_bots_tab.png)

![20260105_040307_05_chain_loaded](test_screenshots/20260105_040307_05_chain_loaded.png)

![20260105_040310_07_FAIL_deeptech](test_screenshots/20260105_040310_07_FAIL_deeptech.png)

![20260105_040312_08_command](test_screenshots/20260105_040312_08_command.png)

![20260105_040314_09_admin](test_screenshots/20260105_040314_09_admin.png)

![20260105_040347_10_FAIL_bot_creation](test_screenshots/20260105_040347_10_FAIL_bot_creation.png)

![20260105_040355_11_console_check](test_screenshots/20260105_040355_11_console_check.png)

