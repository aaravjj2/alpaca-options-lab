"""Auto-generated shim for multi_model_recommendations

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import multi_model_recommendations as _real  # type: ignore
    from financial_dashboard.multi_model_recommendations import *  # type: ignore
except Exception:
    try:
        from src import multi_model_recommendations as _real  # type: ignore
        from src.multi_model_recommendations import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

