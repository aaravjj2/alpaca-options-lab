"""Shim for `strategy_engine_ui` used by layouts.

Attempts to import the real implementation from vendored packages, else
provides a minimal placeholder `create_strategy_analysis_tab`.
"""
try:
    from financial_dashboard.tabs.options_lab.strategy_engine_ui import create_strategy_analysis_tab  # type: ignore
except Exception:
    try:
        from src.ui.callbacks.options_lab.strategy_engine_ui import create_strategy_analysis_tab  # type: ignore
    except Exception:
        def create_strategy_analysis_tab(*args, **kwargs):
            from dash import html
            return html.Div([html.P("Strategy Analysis (placeholder)")])
