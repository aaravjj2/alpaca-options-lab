"""Auto-generated shim for prophet_forecaster

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import prophet_forecaster as _real  # type: ignore
    from financial_dashboard.prophet_forecaster import *  # type: ignore
except Exception:
    try:
        from src import prophet_forecaster as _real  # type: ignore
        from src.prophet_forecaster import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

