"""Auto-generated shim for ai_morning_brief

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import ai_morning_brief as _real  # type: ignore
    from financial_dashboard.ai_morning_brief import *  # type: ignore
except Exception:
    try:
        from src import ai_morning_brief as _real  # type: ignore
        from src.ai_morning_brief import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

