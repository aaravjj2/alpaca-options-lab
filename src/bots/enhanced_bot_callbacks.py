"""
Enhanced Bot UI Callbacks
==========================
Integrates the advanced bot system with the Dash UI
"""

import logging
from dash import Input, Output, State, callback, html, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from datetime import datetime
import json

logger = logging.getLogger(__name__)


def register_enhanced_bot_callbacks(app):
    """Register enhanced bot system callbacks"""
    
    @app.callback(
        Output('bot-config-modal', 'is_open'),
        [Input('create-bot-btn', 'n_clicks'),
         Input('bot-modal-close', 'n_clicks'),
         Input('bot-modal-create', 'n_clicks')],
        [State('bot-config-modal', 'is_open')],
        prevent_initial_call=True
    )
    def toggle_bot_modal(create_clicks, close_clicks, confirm_clicks, is_open):
        """Toggle bot creation modal"""
        from dash import ctx
        
        if not ctx.triggered:
            return is_open
        
        button_id = ctx.triggered[0]['prop_id'].split('.')[0]
        
        if button_id == 'create-bot-btn':
            return True
        elif button_id in ['bot-modal-close', 'bot-modal-create']:
            return False
        
        return is_open
    
    @app.callback(
        [Output('bots-status-cards', 'children'),
         Output('active-bots-count', 'children')],
        [Input('bot-refresh-interval', 'n_intervals'),
         Input('bot-modal-create', 'n_clicks')],
        [State('bot-type-dropdown', 'value'),
         State('bot-ticker-input', 'value'),
         State('bot-params-json', 'value')],
        prevent_initial_call=True
    )
    def update_bot_cards(n_intervals, create_clicks, bot_type, ticker, params_json):
        """Update bot status cards and create new bots"""
        from dash import ctx
        
        try:
            from src.bots.enhanced_bot_system import bot_manager
            
            # Check if we're creating a new bot
            if ctx.triggered and 'bot-modal-create' in ctx.triggered[0]['prop_id']:
                if bot_type and ticker:
                    try:
                        params = json.loads(params_json) if params_json else {}
                        params['ticker'] = ticker
                        
                        bot_id = bot_manager.create_bot(bot_type, params)
                        logger.info(f"Created bot: {bot_id}")
                    except Exception as e:
                        logger.error(f"Bot creation error: {e}")
            
            # Get all bots
            bots = bot_manager.list_bots()
            
            if not bots:
                return (
                    html.Div("No active bots. Click 'Create Bot' to get started.",
                            className="text-muted text-center p-5"),
                    "0"
                )
            
            # Create cards
            cards = []
            for bot in bots:
                status_color = "success" if bot['active'] else "secondary"
                
                card = dbc.Card([
                    dbc.CardHeader([
                        html.H5(bot['name'], className="mb-0"),
                        dbc.Badge(
                            "Active" if bot['active'] else "Inactive",
                            color=status_color,
                            className="float-end"
                        )
                    ]),
                    dbc.CardBody([
                        html.Div([
                            html.Strong("Performance:"),
                            html.Div([
                                html.Span(f"P&L: ", className="text-muted"),
                                html.Span(
                                    f"${bot['performance']['pnl']:.2f}",
                                    className="text-success" if bot['performance']['pnl'] >= 0 else "text-danger"
                                )
                            ]),
                            html.Div([
                                html.Span(f"Win Rate: ", className="text-muted"),
                                html.Span(f"{bot['performance']['win_rate']:.1f}%")
                            ]),
                            html.Div([
                                html.Span(f"Trades: ", className="text-muted"),
                                html.Span(f"{bot['performance']['trades']}")
                            ]),
                            html.Div([
                                html.Span(f"Positions: ", className="text-muted"),
                                html.Span(f"{bot['positions']}")
                            ])
                        ], className="mb-3"),
                        html.Div([
                            dbc.Button("View Details", size="sm", color="primary", className="me-2"),
                            dbc.Button("Stop", size="sm", color="danger", className="me-2",
                                     disabled=not bot['active']),
                            dbc.Button("Delete", size="sm", color="secondary")
                        ])
                    ])
                ], className="mb-3")
                
                cards.append(card)
            
            return html.Div(cards), str(len([b for b in bots if b['active']]))
            
        except Exception as e:
            logger.error(f"Bot cards update error: {e}")
            return html.Div(f"Error: {e}", className="text-danger"), "0"
    
    @app.callback(
        Output('bot-performance-chart', 'figure'),
        [Input('bot-refresh-interval', 'n_intervals')]
    )
    def update_bot_performance_chart(n_intervals):
        """Update bot performance chart"""
        try:
            from src.bots.enhanced_bot_system import bot_manager
            
            bots = bot_manager.list_bots()
            
            if not bots:
                fig = go.Figure()
                fig.update_layout(
                    title="No Bot Data",
                    template='plotly_dark',
                    height=300
                )
                return fig
            
            # Create bar chart of bot P&L
            bot_names = [bot['name'] for bot in bots]
            pnls = [bot['performance']['pnl'] for bot in bots]
            colors = ['green' if pnl >= 0 else 'red' for pnl in pnls]
            
            fig = go.Figure(data=[
                go.Bar(
                    x=bot_names,
                    y=pnls,
                    marker_color=colors,
                    text=[f"${pnl:.2f}" for pnl in pnls],
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                title="Bot P&L Performance",
                xaxis_title="Bot",
                yaxis_title="P&L ($)",
                template='plotly_dark',
                height=300,
                showlegend=False
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Bot performance chart error: {e}")
            fig = go.Figure()
            fig.update_layout(title=f"Error: {e}", template='plotly_dark', height=300)
            return fig
    
    @app.callback(
        Output('bot-signals-feed', 'children'),
        [Input('bot-refresh-interval', 'n_intervals')],
        [State('alpaca-options-store', 'data')]
    )
    def update_bot_signals(n_intervals, options_data):
        """Update bot signals feed"""
        try:
            from src.bots.enhanced_bot_system import bot_manager
            
            if not options_data:
                return html.Div("Load options data to see bot signals",
                              className="text-muted text-center p-3")
            
            bots = bot_manager.list_bots()
            
            if not bots:
                return html.Div("No active bots", className="text-muted text-center p-3")
            
            signals_list = []
            
            for bot in bots:
                if not bot['active']:
                    continue
                
                try:
                    # Run bot analysis
                    result = bot_manager.run_bot(bot['id'], options_data)
                    signals = result.get('signals', {})
                    
                    if signals.get('signal') not in ['NO_TRADE', 'ERROR']:
                        signal_card = dbc.Card([
                            dbc.CardBody([
                                html.H6(bot['name'], className="mb-2"),
                                html.Div([
                                    dbc.Badge(signals['signal'], color="success", className="me-2"),
                                    html.Span(f"Confidence: {signals.get('confidence', 0):.0%}",
                                            className="text-muted")
                                ]),
                                html.Hr(),
                                html.Pre(
                                    json.dumps(signals, indent=2),
                                    style={'fontSize': '10px', 'maxHeight': '150px', 'overflow': 'auto'}
                                )
                            ])
                        ], className="mb-2", color="dark", outline=True)
                        
                        signals_list.append(signal_card)
                        
                except Exception as e:
                    logger.error(f"Bot signal error for {bot['id']}: {e}")
            
            if not signals_list:
                return html.Div("No active signals", className="text-muted text-center p-3")
            
            return html.Div(signals_list)
            
        except Exception as e:
            logger.error(f"Bot signals feed error: {e}")
            return html.Div(f"Error: {e}", className="text-danger p-3")
    
    logger.info("✅ Enhanced bot callbacks registered")


# Export
__all__ = ['register_enhanced_bot_callbacks']
