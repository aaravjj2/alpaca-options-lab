"""Auto-generated shim for _clicker_pa_attr

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import _clicker_pa_attr as _real  # type: ignore
    from financial_dashboard._clicker_pa_attr import *  # type: ignore
except Exception:
    try:
        from src import _clicker_pa_attr as _real  # type: ignore
        from src._clicker_pa_attr import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

