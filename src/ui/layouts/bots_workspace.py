"""
Bots Workspace - Automated Trading Bot Management
==================================================

Provides UI for creating, monitoring, and managing automated trading bots.
Integrates with src/bots/enhanced_bot_system.py
"""

import logging
from dash import html, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

logger = logging.getLogger(__name__)

# Color scheme
COLORS = {
    'background': '#222222',
    'card_bg': '#303030',
    'text': '#FFFFFF',
    'text_muted': '#AAAAAA',
    'success': '#00D084',
    'danger': '#FF6B6B',
    'warning': '#FFD93D',
    'accent': '#6C5CE7',
}


def create_bots_workspace():
    """
    Create the Bots workspace layout with bot creation and monitoring.
    
    Returns:
        html.Div: Complete bots workspace layout
    """
    return html.Div([
        # Header
        html.Div([
            html.H2("🤖 Automated Trading Bots", 
                   style={'color': COLORS['text'], 'marginBottom': '5px'}),
            html.P("Create and manage AI-powered trading strategies",
                  style={'color': COLORS['text_muted'], 'fontSize': '14px'})
        ], style={'marginBottom': '30px'}),
        
        # Bot Creation Card
        dbc.Card([
            dbc.CardHeader([
                html.H4("➕ Create New Bot", 
                       style={'color': COLORS['text'], 'margin': '0'})
            ], style={'backgroundColor': COLORS['card_bg'], 'border': 'none'}),
            dbc.CardBody([
                html.Div([
                    # Strategy selection
                    html.Div([
                        html.Label("Strategy Type", 
                                  style={'color': COLORS['text'], 'marginBottom': '5px', 'display': 'block'}),
                        dcc.Dropdown(
                            id='bot-strategy-dropdown',
                            options=[
                                {'label': '🎯 Iron Condor Bot - Delta-targeted spreads', 'value': 'iron_condor'},
                                {'label': '📈 ML Momentum Bot - ML-powered momentum trading', 'value': 'ml_momentum'},
                                {'label': '⚡ Volatility Arbitrage Bot - IV skew trading', 'value': 'vol_arb'}
                            ],
                            placeholder='Select Strategy Type',
                            style={
                                'backgroundColor': COLORS['background'],
                                'color': COLORS['text']
                            },
                            className='custom-dropdown'
                        )
                    ], style={'marginBottom': '15px'}),
                    
                    # Ticker input
                    html.Div([
                        html.Label("Ticker Symbol", 
                                  style={'color': COLORS['text'], 'marginBottom': '5px', 'display': 'block'}),
                        dcc.Input(
                            id='bot-ticker-input',
                            type='text',
                            placeholder='SPY, TSLA, NVDA...',
                            style={
                                'width': '100%',
                                'padding': '8px',
                                'backgroundColor': COLORS['background'],
                                'border': '1px solid #444',
                                'borderRadius': '4px',
                                'color': COLORS['text']
                            }
                        )
                    ], style={'marginBottom': '15px'}),
                    
                    # Create button
                    html.Button(
                        '🚀 Create Bot',
                        id='enhanced-create-bot-btn',
                        n_clicks=0,
                        style={
                            'width': '100%',
                            'padding': '10px',
                            'backgroundColor': COLORS['success'],
                            'color': 'white',
                            'border': 'none',
                            'borderRadius': '4px',
                            'cursor': 'pointer',
                            'fontSize': '16px',
                            'fontWeight': 'bold'
                        }
                    ),
                    
                    # Status message
                    html.Div(id='bot-creation-status', 
                            style={'marginTop': '10px', 'color': COLORS['text_muted']})
                ])
            ], style={'backgroundColor': COLORS['card_bg'], 'border': 'none'})
        ], style={'backgroundColor': COLORS['card_bg'], 'border': 'none', 'marginBottom': '30px'}),
        
        # Active Bots Section
        html.Div([
            html.H4("📊 Active Bots", 
                   style={'color': COLORS['text'], 'marginBottom': '15px'}),
            html.Div(id='bot-cards-container', children=[
                html.Div([
                    html.P("No active bots", 
                          style={'color': COLORS['text_muted'], 'textAlign': 'center', 'padding': '40px'})
                ], style={'backgroundColor': COLORS['card_bg'], 'borderRadius': '8px'})
            ])
        ], style={'marginBottom': '30px'}),
        
        # Performance Chart
        html.Div([
            html.H4("📈 Bot Performance", 
                   style={'color': COLORS['text'], 'marginBottom': '15px'}),
            dcc.Graph(
                id='bot-performance-chart',
                config={'displayModeBar': False},
                figure={
                    'data': [],
                    'layout': {
                        'paper_bgcolor': COLORS['card_bg'],
                        'plot_bgcolor': COLORS['card_bg'],
                        'font': {'color': COLORS['text']},
                        'xaxis': {'gridcolor': '#444'},
                        'yaxis': {'gridcolor': '#444', 'title': 'P&L ($)'},
                        'margin': {'l': 50, 'r': 20, 't': 40, 'b': 40},
                        'title': 'No data yet'
                    }
                }
            )
        ], style={'marginBottom': '30px'}),
        
        # Live Signals Feed
        html.Div([
            html.H4("🔔 Live Trading Signals", 
                   style={'color': COLORS['text'], 'marginBottom': '15px'}),
            html.Div(
                id='bot-signals-container',
                children=[
                    html.P("No signals yet", 
                          style={'color': COLORS['text_muted'], 'textAlign': 'center', 'padding': '20px'})
                ],
                style={
                    'backgroundColor': COLORS['card_bg'],
                    'borderRadius': '8px',
                    'maxHeight': '400px',
                    'overflowY': 'auto',
                    'padding': '15px'
                }
            )
        ]),
        
        # Auto-refresh interval
        dcc.Interval(id='bot-refresh-interval', interval=10000, n_intervals=0),
        
        # Hidden store for bot data
        dcc.Store(id='bot-data-store', data={}),
        
        # Hidden Modal for configuration (controlled by enhanced_ui_callbacks.py)
        html.Div([
            html.Div([
                html.Div([
                    html.H3("Bot Configuration", style={'color': '#FFFFFF', 'marginBottom': '20px'}),
                    html.P("Strategy and ticker selected above will be used.", 
                           style={'color': '#AAAAAA', 'fontSize': '13px', 'marginBottom': '20px'}),
                    html.Div([
                        html.Button("Cancel", id="enhanced-bot-modal-close", n_clicks=0,
                                   style={'backgroundColor': '#666', 'color': 'white', 'padding': '10px 20px',
                                          'border': 'none', 'borderRadius': '5px', 'marginRight': '10px', 'cursor': 'pointer'}),
                        html.Button("Create", id="enhanced-bot-modal-create", n_clicks=0,
                                   style={'backgroundColor': COLORS['success'], 'color': '#000', 'padding': '10px 20px',
                                          'border': 'none', 'borderRadius': '5px', 'cursor': 'pointer'}),
                    ])
                ], style={
                    'backgroundColor': COLORS['card_bg'],
                    'padding': '30px',
                    'borderRadius': '8px',
                    'maxWidth': '500px',
                    'margin': '100px auto',
                    'boxShadow': '0 4px 6px rgba(0, 0, 0, 0.3)'
                })
            ], style={
                'position': 'fixed',
                'top': '0',
                'left': '0',
                'width': '100%',
                'height': '100%',
                'backgroundColor': 'rgba(0, 0, 0, 0.8)',
                'zIndex': '10000'
            })
        ], id="enhanced-bot-config-modal", style={'display': 'none'})
        
    ], style={
        'padding': '20px',
        'backgroundColor': COLORS['background'],
        'minHeight': '100vh'
    })


# Helper function for creating bot cards
def create_bot_card(bot_id, bot_info):
    """
    Create a card display for a bot.
    
    Args:
        bot_id: Bot identifier
        bot_info: Dict with bot status, performance, etc.
        
    Returns:
        dbc.Card: Bot status card
    """
    status_color = COLORS['success'] if bot_info.get('status') == 'active' else COLORS['text_muted']
    pnl = bot_info.get('performance', {}).get('pnl', 0)
    pnl_color = COLORS['success'] if pnl >= 0 else COLORS['danger']
    
    return dbc.Card([
        dbc.CardBody([
            html.Div([
                # Bot header
                html.Div([
                    html.H5(f"🤖 {bot_info.get('strategy', 'Unknown')} - {bot_info.get('ticker', '??')}", 
                           style={'color': COLORS['text'], 'margin': '0'}),
                    html.Span(
                        bot_info.get('status', 'unknown').upper(),
                        style={
                            'color': status_color,
                            'fontSize': '12px',
                            'fontWeight': 'bold',
                            'padding': '2px 8px',
                            'backgroundColor': 'rgba(255,255,255,0.1)',
                            'borderRadius': '4px'
                        }
                    )
                ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'marginBottom': '15px'}),
                
                # Performance metrics
                html.Div([
                    html.Div([
                        html.P("P&L", style={'color': COLORS['text_muted'], 'fontSize': '12px', 'margin': '0'}),
                        html.P(f"${pnl:,.2f}", 
                              style={'color': pnl_color, 'fontSize': '20px', 'fontWeight': 'bold', 'margin': '0'})
                    ], style={'textAlign': 'center'}),
                    
                    html.Div([
                        html.P("Win Rate", style={'color': COLORS['text_muted'], 'fontSize': '12px', 'margin': '0'}),
                        html.P(f"{bot_info.get('performance', {}).get('win_rate', 0):.1f}%", 
                              style={'color': COLORS['text'], 'fontSize': '20px', 'fontWeight': 'bold', 'margin': '0'})
                    ], style={'textAlign': 'center'}),
                    
                    html.Div([
                        html.P("Trades", style={'color': COLORS['text_muted'], 'fontSize': '12px', 'margin': '0'}),
                        html.P(f"{bot_info.get('performance', {}).get('trades', 0)}", 
                              style={'color': COLORS['text'], 'fontSize': '20px', 'fontWeight': 'bold', 'margin': '0'})
                    ], style={'textAlign': 'center'}),
                    
                    html.Div([
                        html.P("Positions", style={'color': COLORS['text_muted'], 'fontSize': '12px', 'margin': '0'}),
                        html.P(f"{len(bot_info.get('positions', []))}", 
                              style={'color': COLORS['text'], 'fontSize': '20px', 'fontWeight': 'bold', 'margin': '0'})
                    ], style={'textAlign': 'center'})
                ], style={'display': 'grid', 'gridTemplateColumns': 'repeat(4, 1fr)', 'gap': '15px'}),
                
                # Actions
                html.Div([
                    html.Button(
                        '⏸️ Pause',
                        id={'type': 'pause-bot-btn', 'index': bot_id},
                        style={
                            'padding': '6px 12px',
                            'backgroundColor': COLORS['warning'],
                            'color': '#000',
                            'border': 'none',
                            'borderRadius': '4px',
                            'cursor': 'pointer',
                            'fontSize': '12px',
                            'marginRight': '10px'
                        }
                    ),
                    html.Button(
                        '🗑️ Delete',
                        id={'type': 'delete-bot-btn', 'index': bot_id},
                        style={
                            'padding': '6px 12px',
                            'backgroundColor': COLORS['danger'],
                            'color': 'white',
                            'border': 'none',
                            'borderRadius': '4px',
                            'cursor': 'pointer',
                            'fontSize': '12px'
                        }
                    )
                ], style={'marginTop': '15px', 'textAlign': 'right'})
            ])
        ])
    ], style={'backgroundColor': COLORS['card_bg'], 'border': 'none', 'marginBottom': '15px'})
