"""Shim for `alpaca_callbacks` package used by transitional imports.

This attempts to re-export core callbacks from vendored `financial_dashboard`.
If unavailable, it provides no-op registration helpers so imports succeed.
"""
try:
    # Try to re-export common callback registration functions
    from financial_dashboard.tabs.options_lab.alpaca_callbacks import *  # type: ignore
except Exception:
    # Provide safe defaults
    def register_callbacks(app):
        return None
