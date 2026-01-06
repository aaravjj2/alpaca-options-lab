"""Auto-generated shim for trade_journal

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import trade_journal as _real  # type: ignore
    from financial_dashboard.trade_journal import *  # type: ignore
except Exception:
    try:
        from src import trade_journal as _real  # type: ignore
        from src.trade_journal import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

