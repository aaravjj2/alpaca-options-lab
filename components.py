"""Generic shim for `components` top-level imports used across the project.

Where possible re-export from `financial_dashboard.components` otherwise
provide an empty namespace so `import components` doesn't fail.
"""
try:
    from financial_dashboard import components as _real_components  # type: ignore
    # Re-export commonly used symbols dynamically (best-effort)
    for _name in getattr(_real_components, '__all__', []) or []:
        globals()[_name] = getattr(_real_components, _name)
except Exception:
    # no-op placeholder module contents
    __all__ = []
