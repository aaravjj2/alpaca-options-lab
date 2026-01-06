"""Shim for `flow_feed` / `flow_tape` style modules."""
try:
    from financial_dashboard.tabs.market_viz.flow_tape import create_flow_tape  # type: ignore
    from financial_dashboard.tabs.market_viz.flow_tape import generate_mock_flow_data  # type: ignore
except Exception:
    try:
        from src.ui.components.flow_feed import create_whale_stream as create_flow_tape  # type: ignore
        from src.ui.components.flow_feed import generate_mock_flow_data  # type: ignore
    except Exception:
        def create_flow_tape(*args, **kwargs):
            from dash import html
            return html.Div([html.P("Flow Tape (placeholder)")])
