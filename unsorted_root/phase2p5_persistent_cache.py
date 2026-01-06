"""Auto-generated shim for phase2p5_persistent_cache

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import phase2p5_persistent_cache as _real  # type: ignore
    from financial_dashboard.phase2p5_persistent_cache import *  # type: ignore
except Exception:
    try:
        from src import phase2p5_persistent_cache as _real  # type: ignore
        from src.phase2p5_persistent_cache import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

