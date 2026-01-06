Deep-Tech Stack - Release Notes (auto-generated)

Date: 2026-01-04

Highlights:
- Added Deep-Tech dashboard with LOB visualization, TradingView-style charts (lightweight-charts), Agent Workflow panel, and Event Queue monitor.
- E2E Playwright tests implemented and passing locally.
- Added `tradingview_fallback.js` to avoid remote TradingView widget loads (403s) and use local lightweight-charts fallback.

Files changed/added:
- src/ui/components/* (deeptech components)
- assets/tradingview_fallback.js
- tests/test_deeptech_e2e.py
- .github/workflows/e2e.yml (CI)
- prototypes/lob_pybind/* (LOB pybind11 prototype)
- prototypes/agent/* (LangGraph agent prototype)

Next steps:
- Harden pybind11 LOB integration and add unit/integration tests.
- Add a production WSGI config for deployment and CI matrix.
- Add LangGraph agent examples and MCP Playwright integration.
