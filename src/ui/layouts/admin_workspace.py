"""
Admin Workspace with Event Queue
"""

from dash import html
from src.ui.components.event_queue import create_event_queue_component

def create_admin_workspace():
    """Create admin workspace with event queue."""
    return html.Div([
        html.H2("🔧 Admin Dashboard", style={'color': '#FFFFFF', 'marginBottom': '20px'}),
        
        # Health badges section
        html.Div([
            html.H4("📊 System Health", style={'color': '#FFFFFF', 'marginBottom': '15px'}),
            html.Div(id='admin-health-badges-container', children=[
                html.P("Health metrics loading...", style={'color': '#AAAAAA'})
            ])
        ], style={'marginBottom': '30px'}),
        
        # Latency gauges section
        html.Div([
            html.H4("⏱️ Latency Metrics", style={'color': '#FFFFFF', 'marginBottom': '15px'}),
            html.Div(id='admin-latency-gauges-container', children=[
                html.P("Latency metrics loading...", style={'color': '#AAAAAA'})
            ])
        ], style={'marginBottom': '30px'}),
        
        # Event queue (NEW)
        create_event_queue_component()
        
    ], style={'padding': '20px', 'backgroundColor': '#222222', 'minHeight': '100vh'})
