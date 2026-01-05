# Micro-Interaction Catalog — Alpaca Options Lab
**Generated:** January 2, 2026  
**Version:** 1.0.0 (Week 1 Baseline)  
**Purpose:** Document current UI behaviors, timing expectations, and known edge cases for automated testing and UX consistency.

---

## 1. Global Interactions

### 1.1 Keyboard Shortcuts
**File:** `assets/js/hotkeys.js`

| Shortcut | Action | Timing | Edge Cases |
|----------|--------|--------|------------|
| `Ctrl+K` | Open Command Palette | Instant (<50ms) | May conflict with browser shortcuts; requires event.preventDefault() |
| `Ctrl+1-4` | Switch Workspace | <100ms transition | First load may take longer due to lazy loading |
| `Ctrl+R` | Refresh Data | Async (shows spinner) | Multiple rapid presses should debounce |
| `?` | Show Help Modal | Instant | Modal should focus trap and be Esc-dismissible |

**Test Hooks:**
- `data-test-id="command-palette"` for palette modal
- `data-test-id="help-modal"` for help overlay

### 1.2 Workspace Switching
**Behavior:** Tab-based navigation with URL fragment updating  
**Animation:** Fade transition (200ms CSS)  
**Edge Cases:**
- Switching during active callback may cause race condition → Add loading spinner
- Browser back button should respect workspace history

**Playwright Test Pattern:**
```python
await page.click('[data-workspace="scanner"]')
await page.wait_for_selector('#scanner-workspace:not(.loading)')
```

---

## 2. Scanner Workspace Interactions

### 2.1 Hype Gauge Cards
**Component:** `create_hype_gauge()` in `scanner_workspace.py:125`

**Hover Behavior:**
- Cursor: pointer
- Border glow: 2px gold shadow
- Timing: CSS transition 150ms ease-in-out

**Click Behavior:**
- Action: Expand to detailed sentiment breakdown
- Animation: Card slides down (300ms)
- Accessibility: Focus trap in expanded view, Esc to collapse

**Edge Cases:**
- Multiple rapid clicks should be debounced (300ms cooldown)
- Collapsed state should be saved to localStorage

**Test Selectors:**
```python
gauge_card = '[data-test-id="hype-gauge-AAPL"]'
expanded_view = '[data-test-id="hype-gauge-AAPL-expanded"]'
```

### 2.2 Price Chart Interactions
**Component:** `#scanner-price-chart`

**Pan/Zoom:**
- Method: Plotly native drag-to-zoom, double-click reset
- Performance: Should maintain 30fps during drag
- Edge Case: Empty data should show "No data available" placeholder

**Crosshair:**
- Hover shows OHLCV tooltip
- Tooltip follows cursor with 50px offset
- Timing: <16ms update for smooth follow

**Test Pattern:**
```python
chart = page.locator('#scanner-price-chart')
await chart.hover()  # Should show tooltip
bbox = await chart.bounding_box()
await page.mouse.move(bbox['x'] + 100, bbox['y'] + 100)
# Verify tooltip updated position
```

### 2.3 Pattern Alerts Feed
**Component:** `#scanner-pattern-alerts`

**Auto-Scroll:**
- New alerts prepend to top
- Auto-scroll only if user is scrolled to top (within 20px)
- Manual scroll disables auto-scroll until user returns to top

**Alert Dismissal:**
- Click 'X' icon fades out (200ms) then removes from DOM
- Dismissed alerts stored in session (don't reappear on refresh)

**Edge Cases:**
- >50 alerts should paginate or virtual scroll
- Network delay may show stale data → Add timestamp verification

---

## 3. Strategy Workspace Interactions

### 3.1 Options Chain Viewer
**Component:** `#chain-viewer-placeholder`

**Row Selection:**
- Click row highlights (gold border)
- Multi-select: Ctrl+Click adds to selection
- Shift+Click selects range
- Accessibility: Arrow keys navigate, Space selects

**Inline Editing (Quick Order):**
- Double-click price cell opens inline input
- Enter commits, Esc cancels
- Validation: Real-time border color (red if invalid)
- Timing: Debounce validation by 500ms

**Edge Cases:**
- Rapid strikes updates may cause flicker → Use React key stability
- Large chains (>200 rows) should virtualize (react-window)

**Test Pattern:**
```python
chain_row = page.locator('[data-test-id="chain-row-100"]')
await chain_row.click()
assert await chain_row.get_attribute('class') contains 'selected'
```

### 3.2 Strategy Builder
**Component:** `#builder-placeholder`

**Leg Addition:**
- Drag-and-drop from chain OR click "+ Add Leg" button
- Animation: New leg slides in from right (250ms)
- Max legs: 4 (limit enforced with toast notification)

**Payoff Diagram Updates:**
- Trigger: Any leg param change (strike, qty, type)
- Debounce: 300ms to avoid excessive recalcs
- Animation: Smooth curve morph (not abrupt redraw)

**Edge Cases:**
- Invalid combos (e.g., broken spread) show warning banner
- Saving strategy should validate all legs before commit

**Test Hooks:**
```python
add_leg_btn = '[data-test-id="add-leg-btn"]'
leg_editor = '[data-test-id="leg-editor-0"]'
payoff_chart = '[data-test-id="payoff-diagram"]'
```

### 3.3 Greeks Panel
**Component:** `#greeks-panel-placeholder`

**Real-time Updates:**
- WebSocket pushes delta/gamma/vega/theta every 1s
- UI smoothly animates value transitions (no flicker)
- Color codes: Green for positive, Red for negative

**Tooltip Details:**
- Hover Greek name shows definition + formula
- Tooltip appears after 500ms hover (prevent accidental triggers)

---

## 4. Command Workspace Interactions

### 4.1 Position Tracker
**Component:** `#positions-placeholder`

**P&L Updates:**
- Frequency: Every 1s when market open, 5s when closed
- Animation: Flash green/red background on change (500ms fade)
- Sort: Click column headers to sort

**Row Actions:**
- Right-click row shows context menu (Close, Roll, Hedge)
- Keyboard: Select row and press 'C' for close, 'R' for roll

**Edge Cases:**
- Zero positions should show "No open positions" placeholder
- Stale data (>10s) should show warning icon

### 4.2 Trade Operations
**Component:** `#tradeops-placeholder`

**Order Entry:**
- Tab order: Symbol → Type → Strike → Qty → Price → Review
- Real-time validation with inline error messages
- Submit button disabled until all fields valid

**Order Preview:**
- Click "Review" opens modal with all details
- Modal includes Greeks impact, estimated margin
- Timing: Greeks calc should complete in <500ms

**Edge Cases:**
- Market closed should disable order submission
- Paper trading mode should show prominent banner

---

## 5. Admin Workspace Interactions

### 5.1 System Status Panel
**Component:** `#status-placeholder`

**API Health Indicators:**
- Green checkmark: Healthy (<1s latency)
- Yellow warning: Degraded (1-3s latency)
- Red error: Failing (timeout or 5xx)
- Auto-refresh: Every 10s

**Manual Refresh:**
- Click refresh icon triggers immediate check
- Shows loading spinner during check (max 5s timeout)

### 5.2 Log Viewer
**Behavior:**
- Auto-scroll to bottom when new logs arrive
- Filter by level (DEBUG/INFO/WARN/ERROR)
- Search box with 300ms debounce
- Max 500 lines in view (older logs truncated)

**Edge Cases:**
- High-frequency logs (>100/s) should rate-limit UI updates
- Long log lines should wrap or truncate with expand option

---

## 6. Shared Component Behaviors

### 6.1 Loading States
**Pattern:** Skeleton screens > Spinners > Content

**Timing Expectations:**
- <200ms: No loading indicator needed
- 200ms-1s: Show spinner
- >1s: Show skeleton + progress bar
- >5s: Show timeout error

**Test Assertions:**
```python
# Fast loads should not flicker spinners
await page.goto('/scanner')
await expect(page.locator('.spinner')).to_be_hidden(timeout=200)
```

### 6.2 Error Handling
**User-Facing Errors:**
- Toast notifications for transient errors (auto-dismiss 5s)
- Inline error messages for form validation (persist until fixed)
- Modal for critical errors (requires acknowledgment)

**Retry Logic:**
- Failed API calls auto-retry 3x with exponential backoff
- User sees "Retrying..." message after first failure
- After 3 failures, show "Service unavailable" with manual retry button

### 6.3 Responsive Breakpoints
**Breakpoints:**
- Desktop: >1200px (full layout)
- Tablet: 768-1199px (collapsed sidebar, stacked panels)
- Mobile: <768px (single-column, simplified nav)

**Touch Interactions:**
- Swipe left/right to switch workspaces (mobile only)
- Long-press for context menus (replaces right-click)
- Pinch-to-zoom disabled on charts (use native zoom controls)

---

## 7. Accessibility Micro-Interactions

### 7.1 Focus Management
**Modals:**
- Opening modal traps focus (Tab cycles within modal)
- Closing modal returns focus to trigger element
- Esc key always closes top modal

**Dropdowns:**
- Arrow keys navigate options
- Type-ahead search (finds option starting with typed char)
- Enter selects, Esc cancels

### 7.2 Screen Reader Announcements
**Live Regions:**
- Price updates: `aria-live="polite"` (don't interrupt)
- Alerts: `aria-live="assertive"` (interrupt current speech)
- Status changes: Use `role="status"` for non-critical updates

**Example:**
```html
<div id="price-display" aria-live="polite" aria-atomic="true">
  Price: $150.23 (+2.5%)
</div>
```

### 7.3 Keyboard Navigation
**All interactive elements must be reachable via Tab:**
- Logical tab order (left-to-right, top-to-bottom)
- Skip links for power users ("Skip to main content")
- Visual focus indicators (2px gold outline)

---

## 8. Performance Budgets & Timing

| Interaction | Target | Maximum | Fallback |
|-------------|--------|---------|----------|
| Page Load (FCP) | <1s | 2s | Show skeleton |
| Chart Render | <300ms | 1s | Show loading chart |
| API Response | <500ms | 2s | Show retry button |
| Animation Frame | 16ms (60fps) | 33ms (30fps) | Disable animations |
| Keyboard Input Lag | <50ms | 100ms | Debounce |

**Test Assertions:**
```python
# Example: Verify chart renders within budget
start = time.time()
await page.goto('/scanner')
await page.wait_for_selector('#scanner-price-chart svg')
elapsed = time.time() - start
assert elapsed < 1.0, f"Chart took {elapsed:.2f}s (budget: 1s)"
```

---

## 9. Known Issues & Workarounds

### 9.1 TradingView Charts Bug
**Issue:** `dash-tvlwc` throws "Value is undefined" error on `removeSeries()`  
**Workaround:** Currently using Plotly fallback charts  
**Status:** Waiting for upstream fix  
**Test Impact:** Chart tests use Plotly selectors instead of Tvlwc

### 9.2 Rapid Workspace Switching
**Issue:** Race condition if switching before callback completes  
**Workaround:** Debounce workspace switches by 300ms  
**Test Pattern:** Add delays between workspace switches in E2E tests

### 9.3 Mobile Safari Scroll Jank
**Issue:** Fixed headers cause scroll jank on iOS  
**Workaround:** Use `position: sticky` instead of `position: fixed`  
**Test:** Manual testing required (Playwright doesn't emulate iOS scroll behavior perfectly)

---

## 10. Testing Checklist (Week 1 Baseline)

- [x] All major components have stable selectors in `ui_inventory.json`
- [ ] Add `data-test-id` attributes to fragile dynamic elements
- [ ] Update Playwright tests to use new selectors
- [ ] Run full E2E suite and capture baseline screenshots
- [ ] Document any new timing issues discovered
- [ ] Verify accessibility features (WCAG 2.1 AA compliance)

---

**Next Steps (Week 2):**
- Implement quick-order microflow interactions
- Add chain row expand/collapse animations
- Profile and optimize any interactions exceeding performance budgets
