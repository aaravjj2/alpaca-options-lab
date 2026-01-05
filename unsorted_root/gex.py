"""Shim for `gex` chart components (gamma exposure)."""
try:
    from financial_dashboard.components.charts.gex import create_gex_chart, generate_mock_gex_data  # type: ignore
except Exception:
    try:
        from src.ui.components.charts.gex import create_gex_chart, generate_mock_gex_data  # type: ignore
    except Exception:
        def create_gex_chart(*args, **kwargs):
            from dash import html
            return html.Div([html.P("GEX Chart (placeholder)")])
        def generate_mock_gex_data(*args, **kwargs):
            return {}
