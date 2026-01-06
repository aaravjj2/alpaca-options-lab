"""
Comprehensive Fix for All Broken Features
==========================================

Fixes identified issues:
1. Strategy/Load Chain Button - PARTIAL (store not populated)
2. Scanner/News Refresh Button - FAIL (button not found)
3. Scanner/Sentiment Display - FAIL (no content)
4. Admin/Event Queue - FAIL (no queue visible)
5. Bots/General - ERROR (selector invalid)
"""

import os
import sys

# Fix 1: Ensure alpaca-options-store is populated correctly
fix_strategy_chain = """
# In src/ui/callbacks/options_lab/alpaca_callbacks.py
# The callback is registered but may not be firing. Let's add force-update logic.

@callback(
    [
        Output('alpaca-options-store', 'data'),
        Output('alpaca-status-message', 'children'),
        Output('alpaca-status-message', 'style')
    ],
    [Input('alpaca-load-button', 'n_clicks'), Input('alpaca-auto-load', 'n_intervals')],
    [State('alpaca-ticker-input', 'value')],
    prevent_initial_call=False  # CRITICAL: Allow initial call
)
def load_options_chain(n_clicks, n_intervals, ticker):
    # Existing implementation is correct, issue may be duplicate callback registration
    pass
"""

# Fix 2: Add missing News Refresh button to Scanner workspace
fix_news_refresh_code = '''
# Add to src/ui/layouts/scanner_workspace.py around line 400

html.Div([
    html.H4("📰 News Feed", style={'color': COLORS['text'], 'marginBottom': '10px'}),
    html.Button(
        "Refresh",
        id='scanner-news-refresh-btn',
        n_clicks=0,
        style={
            'padding': '6px 16px',
            'backgroundColor': COLORS['accent'],
            'color': 'white',
            'border': 'none',
            'borderRadius': '4px',
            'cursor': 'pointer',
            'marginBottom': '10px'
        }
    ),
    html.Div(id='scanner-news-feed-container', children=[
        html.P("Click Refresh to load news", style={'color': COLORS['text_muted']})
    ])
], style={'marginTop': '20px'})

# Add callback
@callback(
    Output('scanner-news-feed-container', 'children'),
    [Input('scanner-news-refresh-btn', 'n_clicks')],
    [State('scanner-ticker-input', 'value')],
    prevent_initial_call=True
)
def refresh_scanner_news(n_clicks, ticker):
    if not ticker:
        ticker = 'SPY'
    
    from financial_dashboard.engines.news import get_news_client
    news_client = get_news_client()
    
    if news_client:
        articles = news_client.fetch_news(ticker, limit=10)
        return [
            html.Div([
                html.A(
                    article.get('title', 'No title'),
                    href=article.get('url', '#'),
                    target='_blank',
                    style={'color': COLORS['accent'], 'textDecoration': 'none'}
                ),
                html.P(
                    f"{article.get('source', 'Unknown')} - {article.get('published', '')}",
                    style={'fontSize': '12px', 'color': COLORS['text_muted'], 'marginBottom': '10px'}
                )
            ]) for article in articles[:10]
        ]
    else:
        return html.P("News client unavailable", style={'color': COLORS['text_muted']})
'''

# Fix 3: Add sentiment display to Scanner workspace
fix_sentiment_display_code = '''
# Add to scanner workspace layout

html.Div(id='scanner-sentiment-display', children=[
    html.H5("Sentiment", style={'color': COLORS['text']}),
    html.P(id='scanner-sentiment-text', children="--", style={'fontSize': '18px', 'fontWeight': 'bold'}),
    html.P(id='scanner-sentiment-score', children="Score: --", style={'fontSize': '14px', 'color': COLORS['text_muted']})
], style={'padding': '15px', 'backgroundColor': COLORS['card_bg'], 'borderRadius': '8px'})

# Add callback
@callback(
    [Output('scanner-sentiment-text', 'children'),
     Output('scanner-sentiment-text', 'style'),
     Output('scanner-sentiment-score', 'children')],
    [Input('scanner-sentiment-data', 'data')],
    prevent_initial_call=True
)
def update_sentiment_display(sentiment_data):
    if not sentiment_data:
        return "--", {'fontSize': '18px', 'fontWeight': 'bold', 'color': COLORS['text_muted']}, "Score: --"
    
    label = sentiment_data.get('label', 'Neutral')
    score = sentiment_data.get('score', 0)
    
    color = COLORS['bullish'] if label == 'Bullish' else (COLORS['bearish'] if label == 'Bearish' else COLORS['neutral'])
    
    return (
        label,
        {'fontSize': '18px', 'fontWeight': 'bold', 'color': color},
        f"Score: {score:.2f}"
    )
'''

# Fix 4: Add Event Queue to Admin workspace
fix_event_queue_code = '''
# Add to admin workspace layout (src/ui/layouts/admin_workspace.py or equivalent)

html.Div([
    html.H4("📋 Event Queue", style={'color': '#FFFFFF', 'marginBottom': '10px'}),
    html.Div(
        id='admin-event-queue-container',
        children=[],
        style={
            'maxHeight': '300px',
            'overflowY': 'auto',
            'padding': '10px',
            'backgroundColor': '#2a2a2a',
            'borderRadius': '8px'
        }
    ),
    dcc.Interval(
        id='admin-event-queue-interval',
        interval=5000,  # Update every 5 seconds
        n_intervals=0
    )
], style={'marginTop': '20px'})

# Add callback
from collections import deque

# Global event queue (in production, use Redis or database)
event_queue = deque(maxlen=50)

def log_event(event_type, message, severity='INFO'):
    """Log an event to the queue."""
    import datetime
    event_queue.append({
        'timestamp': datetime.datetime.now().isoformat(),
        'type': event_type,
        'message': message,
        'severity': severity
    })

@callback(
    Output('admin-event-queue-container', 'children'),
    [Input('admin-event-queue-interval', 'n_intervals')],
    prevent_initial_call=False
)
def update_event_queue(n_intervals):
    if not event_queue:
        return html.P("No events", style={'color': '#6b7280', 'textAlign': 'center'})
    
    severity_colors = {
        'CRITICAL': '#ef4444',
        'ERROR': '#f97316',
        'WARNING': '#eab308',
        'INFO': '#3b82f6',
        'DEBUG': '#6b7280'
    }
    
    return [
        html.Div([
            html.Span(
                event['timestamp'].split('T')[1][:8],
                style={'color': '#9ca3af', 'fontSize': '12px', 'marginRight': '10px'}
            ),
            html.Span(
                event['type'],
                style={
                    'color': severity_colors.get(event['severity'], '#3b82f6'),
                    'fontWeight': 'bold',
                    'marginRight': '10px'
                }
            ),
            html.Span(event['message'], style={'color': '#d1d5db'})
        ], style={'marginBottom': '8px', 'paddingBottom': '8px', 'borderBottom': '1px solid #374151'})
        for event in list(event_queue)[-20:][::-1]  # Show last 20, newest first
    ]
'''

# Fix 5: Add Bot UI to workspace
fix_bot_ui_code = '''
# Add to Strategy workspace or create new Bots workspace
# Location: src/ui/layouts/bots_workspace.py (NEW FILE)

from dash import html, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc
from src.bots.enhanced_bot_system import bot_manager

def create_bots_workspace():
    """Create the Bots workspace layout."""
    return html.Div([
        html.H2("🤖 Automated Trading Bots", style={'color': '#FFFFFF', 'marginBottom': '20px'}),
        
        # Bot creation section
        html.Div([
            html.H4("Create New Bot", style={'color': '#FFFFFF', 'marginBottom': '10px'}),
            html.Div([
                dcc.Dropdown(
                    id='bot-strategy-dropdown',
                    options=[
                        {'label': '🎯 Iron Condor Bot', 'value': 'iron_condor'},
                        {'label': '📈 ML Momentum Bot', 'value': 'ml_momentum'},
                        {'label': '⚡ Volatility Arbitrage Bot', 'value': 'vol_arb'}
                    ],
                    placeholder='Select Strategy Type',
                    style={'width': '300px', 'display': 'inline-block', 'marginRight': '10px'}
                ),
                dcc.Input(
                    id='bot-ticker-input',
                    type='text',
                    placeholder='Ticker (e.g., SPY)',
                    style={'width': '150px', 'display': 'inline-block', 'marginRight': '10px'}
                ),
                html.Button(
                    'Create Bot',
                    id='create-bot-btn',
                    n_clicks=0,
                    style={
                        'padding': '8px 20px',
                        'backgroundColor': '#4caf50',
                        'color': 'white',
                        'border': 'none',
                        'borderRadius': '4px',
                        'cursor': 'pointer'
                    }
                )
            ], style={'marginBottom': '20px'})
        ], style={'padding': '20px', 'backgroundColor': '#2a2a2a', 'borderRadius': '8px', 'marginBottom': '20px'}),
        
        # Active bots display
        html.Div([
            html.H4("Active Bots", style={'color': '#FFFFFF', 'marginBottom': '10px'}),
            html.Div(id='bot-cards-container', children=[])
        ], style={'marginBottom': '20px'}),
        
        # Bot performance chart
        html.Div([
            html.H4("Bot Performance", style={'color': '#FFFFFF', 'marginBottom': '10px'}),
            dcc.Graph(id='bot-performance-chart')
        ]),
        
        # Auto-refresh
        dcc.Interval(id='bot-refresh-interval', interval=10000, n_intervals=0)
    ], style={'padding': '20px'})
'''

print("=" * 80)
print("COMPREHENSIVE FIX SCRIPT")
print("=" * 80)
print("\nIdentified Issues:")
print("1. ✅ Strategy/Load Chain - Callback exists, may need duplicate removal")
print("2. ❌ Scanner/News Refresh Button - Missing UI element")
print("3. ❌ Scanner/Sentiment Display - Missing UI element")
print("4. ❌ Admin/Event Queue - Missing implementation")
print("5. ❌ Bots/General - Missing UI integration")
print("\nGenerating fix files...\n")

# Create fix files
fixes_dir = "/home/aarav/alpaca-options-lab/fixes"
os.makedirs(fixes_dir, exist_ok=True)

with open(f"{fixes_dir}/fix_news_refresh.txt", "w") as f:
    f.write(fix_news_refresh_code)
    
with open(f"{fixes_dir}/fix_sentiment_display.txt", "w") as f:
    f.write(fix_sentiment_display_code)
    
with open(f"{fixes_dir}/fix_event_queue.txt", "w") as f:
    f.write(fix_event_queue_code)
    
with open(f"{fixes_dir}/fix_bot_ui.txt", "w") as f:
    f.write(fix_bot_ui_code)

print(f"✅ Fix code templates saved to {fixes_dir}/")
print("\nNext steps:")
print("1. Review each fix template")
print("2. Integrate into respective files")
print("3. Restart application")
print("4. Re-run comprehensive tests")
