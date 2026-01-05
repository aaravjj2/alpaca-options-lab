"""
Algo Bots Tab - Options Trading Automation
"""
from dash import html, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_algo_bots_subtab():
    """Create the Algo Bots subtab layout."""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("🤖 Options Bot Configuration", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Strategy Type"),
                                dcc.Dropdown(
                                    id='bot-strategy-type',
                                    options=[
                                        {'label': 'Delta Neutral', 'value': 'delta_neutral'},
                                        {'label': 'Gamma Scalping', 'value': 'gamma_scalping'},
                                        {'label': 'Theta Gang', 'value': 'theta_gang'},
                                        {'label': 'AI Momentum', 'value': 'ai_momentum'}
                                    ],
                                    value='ai_momentum'
                                )
                            ], width=6),
                            dbc.Col([
                                dbc.Label("Target Symbol"),
                                dbc.Input(id='bot-symbol', value='SPY', type='text')
                            ], width=6)
                        ], className="mb-3"),
                        
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Max Allocation ($)"),
                                dbc.Input(id='bot-allocation', value=10000, type='number')
                            ], width=6),
                            dbc.Col([
                                dbc.Label("Risk Level"),
                                dcc.Slider(
                                    id='bot-risk-slider',
                                    min=1, max=10, step=1, value=5,
                                    marks={1: 'Low', 5: 'Med', 10: 'High'}
                                )
                            ], width=6)
                        ], className="mb-3"),
                        
                        dbc.Button(
                            "🚀 Launch Bot", 
                            id='bot-launch-btn', 
                            color="success", 
                            className="w-100"
                        )
                    ])
                ], className="mb-3")
            ], width=4),
            
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("📈 Bot Performance", className="mb-0")
                    ]),
                    dbc.CardBody([
                        dcc.Graph(
                            id='bot-performance-chart',
                            figure=_create_mock_performance_chart(),
                            config={'displayModeBar': False}
                        )
                    ])
                ], className="mb-3")
            ], width=8)
        ]),
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("📝 Execution Log"),
                    dbc.CardBody([
                        html.Div(id='bot-execution-log', children=[
                            html.P("Bot initialized. Waiting for signals...", className="text-muted")
                        ], style={'maxHeight': '200px', 'overflowY': 'auto'})
                    ])
                ])
            ], width=12)
        ])
    ], fluid=True, className="p-3")

def _create_mock_performance_chart():
    """Create a mock performance chart."""
    dates = pd.date_range(start=datetime.now()-timedelta(days=30), periods=30)
    equity = 10000 + np.cumsum(np.random.normal(10, 50, 30))
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=equity,
        mode='lines',
        name='Equity Curve',
        line=dict(color='#00C805', width=2),
        fill='tozeroy',
        fillcolor='rgba(0, 200, 5, 0.1)'
    ))
    
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=40, r=40, t=20, b=40),
        height=300,
        xaxis_title="Date",
        yaxis_title="Equity ($)"
    )
    return fig
