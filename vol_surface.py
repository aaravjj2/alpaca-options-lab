"""Shim for `vol_surface` components."""
try:
    from financial_dashboard.components.charts.vol_surface import create_vol_surface, generate_mock_vol_surface  # type: ignore
except Exception:
    try:
        from src.ui.components.charts.vol_surface import create_vol_surface, generate_mock_vol_surface  # type: ignore
    except Exception:
        def create_vol_surface(*args, **kwargs):
            from dash import html
            return html.Div([html.P("Vol Surface (placeholder)")])
        def generate_mock_vol_surface(*args, **kwargs):
            return {}
