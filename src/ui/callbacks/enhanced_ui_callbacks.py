"""
Callbacks for Event Queue, Bots Workspace, and other new components
=====================================================================

Integrates all new UI components with backend functionality.
"""

import logging
from dash import callback, Input, Output, State, html
import plotly.graph_objects as go
from typing import List, Dict

from src.ui.components.event_queue import (
    EventLogger, 
    render_event_queue,
    log_bot_event,
    log_system_event
)
from src.ui.layouts.bots_workspace import create_bot_card
from src.bots.enhanced_bot_system import bot_manager, IronCondorBot, MLMomentumBot, VolatilityArbitrageBot

logger = logging.getLogger(__name__)


# =============================================================================
# EVENT QUEUE CALLBACKS
# =============================================================================

@callback(
    Output('admin-event-queue-container', 'children'),
    [Input('admin-event-queue-interval', 'n_intervals'),
     Input('event-severity-filter', 'value')],
    prevent_initial_call=False
)
def update_event_queue(n_intervals, severity_filter):
    """Update event queue display with optional severity filtering."""
    try:
        # Get events with optional filtering
        if severity_filter and severity_filter != 'ALL':
            events = EventLogger.get_events(limit=50, severity_filter=[severity_filter])
        else:
            events = EventLogger.get_events(limit=50)
        
        return render_event_queue(events)
    except Exception as e:
        logger.error(f"Error updating event queue: {e}")
        return html.P("Error loading events", style={'color': '#ef4444'})


@callback(
    Output('event-queue-clear-btn', 'n_clicks'),
    [Input('event-queue-clear-btn', 'n_clicks')],
    prevent_initial_call=True
)
def clear_event_queue(n_clicks):
    """Clear all events from the queue."""
    if n_clicks:
        EventLogger.clear_events()
        log_system_event('EventQueue', 'Queue cleared by user', 'INFO')
    return 0


# =============================================================================
# BOTS WORKSPACE CALLBACKS
# =============================================================================

@callback(
    Output('enhanced-bot-config-modal', 'is_open'),
    [Input('enhanced-create-bot-btn', 'n_clicks'),
     Input('enhanced-bot-modal-close', 'n_clicks'),
     Input('enhanced-bot-modal-create', 'n_clicks')],
    [State('enhanced-bot-config-modal', 'is_open')],
    prevent_initial_call=True
)
def toggle_bot_modal(create_clicks, close_clicks, confirm_clicks, is_open):
    """Toggle bot configuration modal."""
    from dash import ctx
    print(f"DEBUG: toggle_bot_modal triggered by {ctx.triggered_id}")
    
    if ctx.triggered_id == 'enhanced-create-bot-btn':
        return True
    return False


@callback(
    [Output('bot-creation-status', 'children'),
     Output('bot-creation-status', 'style')],
    [Input('enhanced-bot-modal-create', 'n_clicks')],
    [State('bot-strategy-dropdown', 'value'),
     State('bot-ticker-input', 'value')],
    prevent_initial_call=True
)
def create_new_bot(n_clicks, strategy_type, ticker):
    """Create a new trading bot based on selected strategy."""
    if not n_clicks:
        return "", {}
    
    if not strategy_type:
        return "⚠️ Please select a strategy type", {'color': '#eab308'}
    
    if not ticker:
        ticker = 'SPY'
    
    ticker = ticker.upper().strip()
    bot_id = f"{strategy_type}_{ticker}_{n_clicks}"
    
    try:
        # Create params dict for bot constructor
        params = {
            'ticker': ticker,
            'bot_id': bot_id,
            'dte_min': 30,
            'dte_max': 45,
            'delta_target': 0.16,
        }
        
        # Create bot instance based on strategy type
        if strategy_type == 'iron_condor':
            bot = IronCondorBot(params)
            strategy_name = "Iron Condor"
        elif strategy_type == 'ml_momentum':
            bot = MLMomentumBot(params)
            strategy_name = "ML Momentum"
        elif strategy_type == 'vol_arb':
            bot = VolatilityArbitrageBot(params)
            strategy_name = "Volatility Arbitrage"
        else:
            return f"❌ Unknown strategy type: {strategy_type}", {'color': '#ef4444'}
        
        # Register bot with manager
        bot_manager.bots[bot.bot_id] = bot
        bot_manager.bot_status[bot.bot_id] = 'active'
        
        log_bot_event(bot.bot_id, 'CREATED', f"{strategy_name} bot for {ticker}")
        
        return (
            f"✅ Created {strategy_name} bot for {ticker}",
            {'color': '#00D084', 'fontWeight': 'bold'}
        )
    
    except Exception as e:
        logger.error(f"Error creating bot: {e}")
        log_system_event('BotCreation', f"Failed to create bot: {e}", 'ERROR')
        return f"❌ Error: {str(e)}", {'color': '#ef4444'}


@callback(
    Output('bot-cards-container', 'children'),
    [Input('bot-refresh-interval', 'n_intervals'),
     Input('create-bot-btn', 'n_clicks')],
    prevent_initial_call=False
)
def update_bot_cards(n_intervals, n_clicks):
    """Update bot status cards display."""
    try:
        if not bot_manager.bots:
            return html.Div([
                html.P("No active bots", 
                      style={'color': '#AAAAAA', 'textAlign': 'center', 'padding': '40px'})
            ], style={'backgroundColor': '#303030', 'borderRadius': '8px'})
        
        cards = []
        for bot_id, bot in bot_manager.bots.items():
            bot_info = {
                'strategy': bot.__class__.__name__.replace('Bot', ''),
                'ticker': bot.ticker,
                'status': bot_manager.bot_status.get(bot_id, 'unknown'),
                'performance': {
                    'pnl': bot.performance.get('pnl', 0),
                    'win_rate': bot.performance.get('win_rate', 0) * 100,
                    'trades': bot.performance.get('trades', 0),
                    'wins': bot.performance.get('wins', 0),
                    'losses': bot.performance.get('losses', 0)
                },
                'positions': bot.positions
            }
            cards.append(create_bot_card(bot_id, bot_info))
        
        return cards
    
    except Exception as e:
        logger.error(f"Error updating bot cards: {e}")
        return html.P(f"Error: {str(e)}", style={'color': '#ef4444'})


@callback(
    Output('bot-performance-chart', 'figure'),
    [Input('bot-refresh-interval', 'n_intervals'),
     Input('create-bot-btn', 'n_clicks')],
    prevent_initial_call=False
)
def update_bot_performance_chart(n_intervals, n_clicks):
    """Update bot performance chart."""
    try:
        if not bot_manager.bots:
            return {
                'data': [],
                'layout': {
                    'paper_bgcolor': '#303030',
                    'plot_bgcolor': '#303030',
                    'font': {'color': '#FFFFFF'},
                    'xaxis': {'visible': False},
                    'yaxis': {'visible': False},
                    'annotations': [{
                        'text': 'No bots yet',
                        'showarrow': False,
                        'font': {'size': 16, 'color': '#AAAAAA'}
                    }]
                }
            }
        
        # Collect P&L data for each bot
        bot_ids = []
        pnls = []
        colors = []
        
        for bot_id, bot in bot_manager.bots.items():
            bot_ids.append(f"{bot.ticker} ({bot.__class__.__name__.replace('Bot', '')})")
            pnl = bot.performance.get('pnl', 0)
            pnls.append(pnl)
            colors.append('#00D084' if pnl >= 0 else '#FF6B6B')
        
        fig = go.Figure(data=[
            go.Bar(
                x=bot_ids,
                y=pnls,
                marker_color=colors,
                text=[f"${pnl:,.2f}" for pnl in pnls],
                textposition='auto',
            )
        ])
        
        fig.update_layout(
            paper_bgcolor='#303030',
            plot_bgcolor='#303030',
            font={'color': '#FFFFFF'},
            xaxis={'gridcolor': '#444', 'title': ''},
            yaxis={'gridcolor': '#444', 'title': 'P&L ($)'},
            margin={'l': 50, 'r': 20, 't': 40, 'b': 80},
            title={'text': 'Bot Performance Comparison', 'font': {'size': 16}}
        )
        
        return fig
    
    except Exception as e:
        logger.error(f"Error updating performance chart: {e}")
        return {}


@callback(
    Output('bot-signals-container', 'children'),
    [Input('bot-refresh-interval', 'n_intervals')],
    [State('alpaca-options-store', 'data')],
    prevent_initial_call=False
)
def update_bot_signals(n_intervals, options_data):
    """Update live trading signals from all active bots."""
    try:
        if not bot_manager.bots:
            return html.P("No signals yet", 
                         style={'color': '#AAAAAA', 'textAlign': 'center', 'padding': '20px'})
        
        signals = []
        
        for bot_id, bot in bot_manager.bots.items():
            if bot_manager.bot_status.get(bot_id) != 'active':
                continue
            
            try:
                # Run bot analysis to get signals
                signal = bot.analyze(options_data or {})
                
                if signal:
                    signals.append(html.Div([
                        html.Div([
                            html.Span(f"🤖 {bot.ticker}", 
                                     style={'fontWeight': 'bold', 'color': '#FFFFFF', 'marginRight': '10px'}),
                            html.Span(f"{bot.__class__.__name__.replace('Bot', '')}", 
                                     style={'color': '#AAAAAA', 'fontSize': '12px'})
                        ], style={'marginBottom': '6px'}),
                        
                        html.Div([
                            html.Span(
                                signal.get('action', 'HOLD'),
                                style={
                                    'padding': '4px 8px',
                                    'backgroundColor': '#00D084' if signal.get('action') == 'BUY' else '#FF6B6B',
                                    'color': 'white',
                                    'borderRadius': '4px',
                                    'fontSize': '12px',
                                    'fontWeight': 'bold',
                                    'marginRight': '10px'
                                }
                            ),
                            html.Span(signal.get('reason', 'No reason'), 
                                     style={'color': '#d1d5db', 'fontSize': '13px'})
                        ]),
                        
                        html.P(f"Confidence: {signal.get('confidence', 0):.1%}", 
                              style={'color': '#9ca3af', 'fontSize': '12px', 'marginTop': '6px', 'marginBottom': '0'})
                        
                    ], style={
                        'padding': '12px',
                        'backgroundColor': '#2a2a2a',
                        'borderRadius': '6px',
                        'marginBottom': '10px',
                        'border': '1px solid #444'
                    }))
            except Exception as bot_error:
                logger.error(f"Error analyzing bot {bot_id}: {bot_error}")
                continue
        
        if not signals:
            return html.P("No signals at this time", 
                         style={'color': '#AAAAAA', 'textAlign': 'center', 'padding': '20px'})
        
        return signals
    
    except Exception as e:
        logger.error(f"Error updating bot signals: {e}")
        return html.P(f"Error: {str(e)}", style={'color': '#ef4444'})


# =============================================================================
# SCANNER WORKSPACE CALLBACKS
# =============================================================================

@callback(
    [Output('scanner-sentiment-label', 'children'),
     Output('scanner-sentiment-label', 'style'),
     Output('scanner-sentiment-score', 'children')],
    [Input('scanner-sentiment-data', 'data')]
)
def update_sentiment_display(sentiment_data):
    """Update the sentiment display based on data store."""
    if not sentiment_data:
        return "Neutral", {'color': '#FFD93D', 'margin': '0'}, "Score: 0.50"
    
    score = sentiment_data.get('score', 0.5)
    
    # Determine sentiment label and color
    if score >= 0.7:
        label = "Bullish"
        color = '#4caf50'
    elif score >= 0.6:
        label = "Slightly Bullish"
        color = '#8bc34a'
    elif score >= 0.4:
        label = "Neutral"
        color = '#FFD93D'
    elif score >= 0.3:
        label = "Slightly Bearish"
        color = '#ff9800'
    else:
        label = "Bearish"
        color = '#f44336'
    
    style = {'color': color, 'margin': '0'}
    score_text = f"Score: {score:.2f}"
    
    return label, style, score_text


@callback(
    Output('scanner-sentiment-data', 'data'),
    [Input('scanner-selected-symbol', 'data'),
     Input('scanner-hype-interval', 'n_intervals')]
)
def update_sentiment_data(symbol, n_intervals):
    """Update sentiment data for the selected symbol."""
    import random
    
    # TODO: Replace with actual sentiment analysis
    # For now, generate random sentiment data
    score = random.uniform(0.3, 0.8)
    
    return {
        'symbol': symbol or 'SPY',
        'score': score,
        'timestamp': str(n_intervals)
    }


@callback(
    Output('scanner-news-interval', 'n_intervals'),
    [Input('scanner-news-refresh-btn', 'n_clicks')],
    prevent_initial_call=True
)
def refresh_news_feed(n_clicks):
    """Refresh news feed when button is clicked."""
    if n_clicks:
        log_system_event('Scanner', 'News feed refreshed manually', 'INFO')
    return 0


# =============================================================================
# INTEGRATION FUNCTION
# =============================================================================

def register_enhanced_ui_callbacks(app):
    """
    Register all enhanced UI callbacks with the Dash app.
    
    This function is called from run.py to integrate all new components.
    """
    logger.info("✅ Enhanced UI callbacks registered")
    log_system_event('CallbackSystem', 'Enhanced UI callbacks registered', 'INFO')
    return True
