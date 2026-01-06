"""Auto-generated shim for mlflow_tracker

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import mlflow_tracker as _real  # type: ignore
    from financial_dashboard.mlflow_tracker import *  # type: ignore
except Exception:
    try:
        from src import mlflow_tracker as _real  # type: ignore
        from src.mlflow_tracker import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

