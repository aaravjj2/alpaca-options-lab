"""Auto-generated shim for seaborn

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import seaborn as _real  # type: ignore
    from financial_dashboard.seaborn import *  # type: ignore
except Exception:
    try:
        from src import seaborn as _real  # type: ignore
        from src.seaborn import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

