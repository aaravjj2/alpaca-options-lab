"""Auto-generated shim for pipelines

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import pipelines as _real  # type: ignore
    from financial_dashboard.pipelines import *  # type: ignore
except Exception:
    try:
        from src import pipelines as _real  # type: ignore
        from src.pipelines import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

