"""Shim for `research_lab` / research UI package."""
try:
    from research_ui.tabs.research import register_research_callbacks  # type: ignore
except Exception:
    try:
        from src.ui.tabs.research import register_research_callbacks  # type: ignore
    except Exception:
        def register_research_callbacks(app):
            return None
