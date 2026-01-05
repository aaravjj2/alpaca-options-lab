"""Auto-generated shim for auto_trading_engine

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import auto_trading_engine as _real  # type: ignore
    from financial_dashboard.auto_trading_engine import *  # type: ignore
except Exception:
    try:
        from src import auto_trading_engine as _real  # type: ignore
        from src.auto_trading_engine import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

