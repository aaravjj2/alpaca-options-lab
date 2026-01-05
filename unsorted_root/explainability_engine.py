"""Auto-generated shim for explainability_engine

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import explainability_engine as _real  # type: ignore
    from financial_dashboard.explainability_engine import *  # type: ignore
except Exception:
    try:
        from src import explainability_engine as _real  # type: ignore
        from src.explainability_engine import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

