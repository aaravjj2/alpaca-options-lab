# Alpaca Options Lab - E2E Test Report

**Timestamp:** 2026-01-02T23:36:34.797895
**URL:** http://localhost:8053

## Summary

| Metric | Value |
|--------|-------|
| Total Tests | 6 |
| ✅ Passed | 5 |
| ❌ Failed | 1 |
| Pass Rate | 83.3% |
| Page Load | 4029ms |
| Total Time | 11025ms |

## Test Results

### ✅ Dashboard Load

### ✅ Initial Page Elements

**Checks:**
- ✅ Body exists
- ✅ Ticker Input
- ✅ Load Chain Button
- ✅ Main Workspace Tabs

### ✅ Hype Gauges

**Details:**
```json
{
  "container_exists": true,
  "gauge_count": 4
}
```

### ✅ TradingView Chart

**Details:**
```json
{
  "container_selector": "#scanner-tv-chart-container",
  "container_exists": true,
  "canvas_exists": true,
  "canvas_size": "676x422",
  "screenshot": "tv_chart_area.png"
}
```

### ❌ Symbol Buttons

**Details:**
```json
[
  {
    "symbol": "NVDA",
    "exists": false
  },
  {
    "symbol": "TSLA",
    "exists": false
  },
  {
    "symbol": "SPY",
    "exists": false
  },
  {
    "symbol": "GLD",
    "exists": false
  }
]
```

### ✅ Tab Navigation

**Tabs:**
- ✅ Scanner
- ✅ Strategy
- ✅ Command
- ✅ Admin

## Console Errors

- `Failed to load resource: the server responded with a status of 403 ()`
- `Failed to load resource: the server responded with a status of 403 ()`
- `Failed to load resource: the server responded with a status of 403 ()`
- `TypeError: chart.addCandlestickSeries is not a function
    at Object.render_chart (http://localhost:8053/assets/render_tv_chart.js?m=1767374715.6409833:62:41)
    at ns.8f1a35b1f7e057d8c421a3b1776fe5`
- `Failed to load resource: the server responded with a status of 404 ()`

## Chart-Related Console Logs

- `📈 TVLWC Error Suppressor initialized`
- `📈 Triggering Custom TV Chart Render... [Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object, Object]`
- `📈 Rendering TV Chart manually with 412 points`
