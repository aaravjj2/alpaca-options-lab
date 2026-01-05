"""Auto-generated shim for strategy_builder_pro

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import strategy_builder_pro as _real  # type: ignore
    from financial_dashboard.strategy_builder_pro import *  # type: ignore
except Exception:
    try:
        from src import strategy_builder_pro as _real  # type: ignore
        from src.strategy_builder_pro import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

