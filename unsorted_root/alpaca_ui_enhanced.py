"""Shim for `alpaca_ui_enhanced` — re-export real implementations when present.

Prefer vendored `financial_dashboard.tabs.options_lab.alpaca_ui_enhanced` or
`src.ui.callbacks.options_lab.alpaca_ui_enhanced`. If neither exist, provide
lightweight placeholders to avoid ImportError at runtime.
"""
try:
    from financial_dashboard.tabs.options_lab.alpaca_ui_enhanced import *  # type: ignore
except Exception:
    try:
        from src.ui.callbacks.options_lab.alpaca_ui_enhanced import *  # type: ignore
    except Exception:
        # Minimal fallback
        def create_consolidated_options_layout(*args, **kwargs):
            from dash import html
            return html.Div([html.H3("Alpaca UI (placeholder)")])
