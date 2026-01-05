"""Auto-generated shim for live_market_data

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import live_market_data as _real  # type: ignore
    from financial_dashboard.live_market_data import *  # type: ignore
except Exception:
    try:
        from src import live_market_data as _real  # type: ignore
        from src.live_market_data import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

