"""Auto-generated shim for layout_v2

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import layout_v2 as _real  # type: ignore
    from financial_dashboard.layout_v2 import *  # type: ignore
except Exception:
    try:
        from src import layout_v2 as _real  # type: ignore
        from src.layout_v2 import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

