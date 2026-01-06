"""
Options Trading Bots UI Components

Provides Dash layout and callbacks for managing autonomous options trading bots.
"""

from dash import html, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


def create_options_bots_layout() -> dbc.Container:
    """Create main layout for Options Trading Bots"""
    
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H3([
                    html.I(className="bi bi-robot me-2"),
                    "🤖 Options Trading Bots"
                ], className="mb-0"),
                html.P(
                    "Autonomous bots that trade options based on AI signals and market conditions",
                    className="text-muted"
                )
            ], width=8),
            dbc.Col([
                dbc.Button(
                    [html.I(className="bi bi-plus-circle me-2"), "Create Bot"],
                    id="enhanced-create-bot-btn",
                    color="primary",
                    className="float-end",
                    style={"position": "relative", "zIndex": 1000}  # Ensure button is always clickable
                )
            ], width=4)
        ], className="mb-4"),
        
        # Bot Status Cards
        html.Div(id="bots-status-cards", className="mb-4", **{"data-test-id": "bots-status-cards"}),
        
        # Active Bots Table
        dbc.Card([
            dbc.CardHeader([
                html.Strong("Active Bots"),
                dbc.Badge(id="active-bots-count", color="success", className="ms-2")
            ]),
            dbc.CardBody([
                html.Div(id="active-bots-table")
            ])
        ], className="mb-4"),
        
        # Bot Configuration Modal
        dbc.Modal([
            dbc.ModalHeader("Create New Options Bot"),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Bot Name"),
                        dbc.Input(id="enhanced-bot-name", placeholder="My Iron Condor Bot"),
                    ], width=6),
                    dbc.Col([
                        dbc.Label("Strategy"),
                        dbc.Select(
                            id="bot-strategy-dropdown",
                            options=[
                                {"label": "Iron Condor (Neutral)", "value": "iron_condor"},
                                {"label": "Credit Spread (Income)", "value": "credit_spread"},
                                {"label": "Debit Spread (Directional)", "value": "debit_spread"},
                                {"label": "Covered Call (Income)", "value": "covered_call"},
                                {"label": "Protective Put (Hedge)", "value": "protective_put"},
                                {"label": "ML Momentum (AI)", "value": "ml_momentum"},
                                {"label": "Volatility Arbitrage", "value": "vol_arb"},
                            ],
                            value="iron_condor"
                        )
                    ], width=6)
                ], className="mb-3"),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Symbol"),
                        dbc.Input(id="bot-ticker-input", placeholder="SPY", value="SPY"),
                    ], width=4),
                    dbc.Col([
                        dbc.Label("Capital Allocation ($)"),
                        dbc.Input(id="enhanced-bot-capital", type="number", value=10000),
                    ], width=4),
                    dbc.Col([
                        dbc.Label("Max Positions"),
                        dbc.Input(id="enhanced-bot-max-pos", type="number", value=3),
                    ], width=4)
                ], className="mb-3"),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Min DTE (days)"),
                        dbc.Input(id="enhanced-bot-min-dte", type="number", value=30),
                    ], width=4),
                    dbc.Col([
                        dbc.Label("Max DTE (days)"),
                        dbc.Input(id="enhanced-bot-max-dte", type="number", value=60),
                    ], width=4),
                    dbc.Col([
                        dbc.Label("Min Prob (%)"),
                        dbc.Input(id="enhanced-bot-min-prob", type="number", value=65),
                    ], width=4)
                ], className="mb-3"),
                
                dbc.Alert([
                    html.I(className="bi bi-info-circle me-2"),
                    "Bots will execute trades automatically based on market signals. Monitor performance regularly."
                ], color="info", className="mb-0"),
                
                # Feedback area for creation
                html.Div(id="bot-creation-status", className="mt-2")
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancel", id="enhanced-bot-modal-close", color="secondary"),
                dbc.Button("Create Bot", id="enhanced-bot-modal-create", color="primary")
            ])
        ], id="enhanced-bot-config-modal", size="lg"),
        
        # Bot Performance Section
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Bot Performance"),
                    dbc.CardBody([
                        dcc.Graph(id="bot-performance-chart", config={'displayModeBar': False})
                    ])
                ])
            ], width=8),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Performance Metrics"),
                    dbc.CardBody(id="bot-metrics-display")
                ])
            ], width=4)
        ]),
        
        # Hidden stores
        dcc.Store(id="bots-store", data=[]),
        dcc.Interval(id="bot-update-interval", interval=10000, n_intervals=0)  # 10 sec updates
        
    ], fluid=True)


def create_bot_status_card(bot_data: Dict) -> dbc.Card:
    """Create status card for a single bot"""
    status_colors = {
        'idle': 'secondary',
        'analyzing': 'info',
        'executing': 'warning',
        'monitoring': 'primary',
        'error': 'danger'
    }
    
    status = bot_data.get('status', 'idle')
    perf = bot_data.get('performance', {})
    
    return dbc.Card([
        dbc.CardHeader([
            html.Strong(bot_data.get('name', 'Bot')),
            dbc.Badge(
                status.upper(),
                color=status_colors.get(status, 'secondary'),
                className="ms-2"
            ),
            dbc.Badge(
                bot_data.get('strategy', 'unknown').replace('_', ' ').title(),
                color="light",
                text_color="dark",
                className="ms-2"
            )
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Small("Symbol", className="text-muted"),
                    html.H5(bot_data.get('symbol', 'N/A'), className="mb-0")
                ], width=3),
                dbc.Col([
                    html.Small("Active Positions", className="text-muted"),
                    html.H5(perf.get('active_positions', 0), className="mb-0")
                ], width=3),
                dbc.Col([
                    html.Small("Total P&L", className="text-muted"),
                    html.H5(
                        f"${perf.get('total_pnl', 0):.2f}",
                        className=f"mb-0 text-{'success' if perf.get('total_pnl', 0) >= 0 else 'danger'}"
                    )
                ], width=3),
                dbc.Col([
                    html.Small("Win Rate", className="text-muted"),
                    html.H5(f"{perf.get('win_rate', 0):.1f}%", className="mb-0")
                ], width=3)
            ]),
            html.Hr(),
            dbc.ButtonGroup([
                dbc.Button("View", id={'type': 'bot-view-btn', 'index': bot_data.get('name')}, 
                          size="sm", color="info", outline=True),
                dbc.Button("Pause", id={'type': 'bot-pause-btn', 'index': bot_data.get('name')}, 
                          size="sm", color="warning", outline=True),
                dbc.Button("Stop", id={'type': 'bot-stop-btn', 'index': bot_data.get('name')}, 
                          size="sm", color="danger", outline=True)
            ], className="float-end")
        ])
    ], className="mb-3")


def register_bot_callbacks(app):
    """Register callbacks for bot UI"""
    
    # NOTE: Modal toggling is handled by enhanced_ui_callbacks.py (toggle_bot_modal)
    # We do not register a duplicate callback here to avoid conflicts.
    pass
    

    
    @app.callback(
        Output("bots-store", "data"),
        [Input("enhanced-bot-modal-create", "n_clicks")],
        [State("enhanced-bot-name", "value"),
         State("bot-strategy-dropdown", "value"),
         State("bot-ticker-input", "value"),
         State("enhanced-bot-capital", "value"),
         State("enhanced-bot-max-pos", "value"),
         State("enhanced-bot-min-dte", "value"),
         State("enhanced-bot-max-dte", "value"),
         State("enhanced-bot-min-prob", "value"),
         State("bots-store", "data")],
        prevent_initial_call=True
    )
    def create_bot(n_clicks, name, strategy, symbol, capital, max_pos, min_dte, max_dte, min_prob, existing_bots):
        """Create a new trading bot"""
        if not n_clicks or not name:
            return existing_bots or []
        
        try:
            from src.engines.options_bot_engine import register_bot, BotConfig, BotStrategy
            
            # Using default position size of 2% as we removed the input to make space for min_prob
            config = BotConfig(
                name=name,
                strategy=BotStrategy(strategy),
                symbol=symbol or "SPY",
                max_positions=int(max_pos or 3),
                position_size_pct=0.02,
                min_dte=int(min_dte or 30),
                max_dte=int(max_dte or 60)
            )
            
            # Potentially use min_prob if config supports it
            if hasattr(config, 'min_prob'):
                config.min_prob = float(min_prob or 65) / 100
            
            bot = register_bot(name, config, float(capital or 10000))
            
            # Add to store
            bot_data = {
                'name': name,
                'strategy': strategy,
                'symbol': symbol,
                'capital': capital,
                'status': 'idle',
                'performance': bot.get_performance_summary()
            }
            
            existing_bots = existing_bots or []
            existing_bots.append(bot_data)
            
            logger.info(f"Created bot: {name}")
            return existing_bots
            
        except Exception as e:
            logger.error(f"Error creating bot: {e}")
            return existing_bots or []
    
    @app.callback(
        [Output("bots-status-cards", "children"),
         Output("active-bots-count", "children")],
        [Input("bot-update-interval", "n_intervals"),
         Input("bots-store", "data")]
    )
    def update_bots_display(n_intervals, bots_data):
        """Update bot status cards"""
        if not bots_data:
            return html.Div(
                "No active bots. Click 'Create Bot' above to get started.", 
                className="text-muted text-center p-5",
                style={"pointerEvents": "none"}  # Don't block clicks
            ), "0"
        
        cards = [create_bot_status_card(bot) for bot in bots_data]
        return html.Div(cards), str(len(bots_data))
    
    @app.callback(
        Output("bot-performance-chart", "figure"),
        [Input("bot-update-interval", "n_intervals"),
         Input("bots-store", "data")]
    )
    def update_performance_chart(n_intervals, bots_data):
        """Update aggregate performance chart"""
        if not bots_data:
            fig = go.Figure()
            fig.add_annotation(
                text="Create bots to see performance",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=16, color='gray')
            )
            fig.update_layout(
                template="plotly_white",
                height=400
            )
            return fig
        
        # Create performance comparison chart
        fig = go.Figure()
        
        for bot in bots_data:
            perf = bot.get('performance', {})
            fig.add_trace(go.Bar(
                name=bot.get('name'),
                x=['Total P&L', 'Win Rate', 'Avg P&L'],
                y=[perf.get('total_pnl', 0), 
                   perf.get('win_rate', 0),
                   perf.get('avg_pnl', 0)]
            ))
        
        fig.update_layout(
            title="Bots Performance Comparison",
            barmode='group',
            template="plotly_white",
            height=400,
            showlegend=True
        )
        
        return fig
