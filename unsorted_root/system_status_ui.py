"""Shim for `system_status_ui` used by layouts and admin pages."""
try:
    from financial_dashboard.tabs.options_lab.system_status_ui import create_system_status_panel  # type: ignore
except Exception:
    try:
        from src.ui.callbacks.options_lab.system_status_ui import create_system_status_panel  # type: ignore
    except Exception:
        def create_system_status_panel(*args, **kwargs):
            from dash import html
            return html.Div([html.Small("System Status (placeholder)")])
