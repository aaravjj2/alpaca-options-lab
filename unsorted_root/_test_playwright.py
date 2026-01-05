"""Auto-generated shim for _test_playwright

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import _test_playwright as _real  # type: ignore
    from financial_dashboard._test_playwright import *  # type: ignore
except Exception:
    try:
        from src import _test_playwright as _real  # type: ignore
        from src._test_playwright import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

