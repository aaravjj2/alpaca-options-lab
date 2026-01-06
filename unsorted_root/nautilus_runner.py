"""Auto-generated shim for nautilus_runner

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import nautilus_runner as _real  # type: ignore
    from financial_dashboard.nautilus_runner import *  # type: ignore
except Exception:
    try:
        from src import nautilus_runner as _real  # type: ignore
        from src.nautilus_runner import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

