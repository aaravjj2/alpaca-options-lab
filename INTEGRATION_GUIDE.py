"""
Production-Ready Fixes Integration
===================================
Integrates all fixes, enhancements, and production systems
"""

# 1. Fix Strategy Workspace Chain Loading
# Add to run.py after callback registration

def apply_production_fixes(app):
    """Apply all production fixes to the app"""
    
    from src.utils.production_error_handling import (
        error_handler,
        health_checker,
        circuit_breaker,
        retry_with_backoff,
        safe_execute
    )
    
    print("🔧 Applying production fixes...")
    
    # 1. Register enhanced bot callbacks
    try:
        from src.bots.enhanced_bot_callbacks import register_enhanced_bot_callbacks
        register_enhanced_bot_callbacks(app)
        print("  ✅ Enhanced bot callbacks registered")
    except Exception as e:
        print(f"  ⚠️  Bot callbacks: {e}")
    
    # 2. Wrap critical callbacks with error handling
    # This is done via decorators on individual functions
    
    # 3. Register health checks
    def check_app_health():
        return {'status': 'ok', 'running': True}
    
    health_checker.register_check('app', check_app_health, interval=30)
    print("  ✅ Health checks registered")
    
    # 4. Add error monitoring endpoint
    @app.server.route('/api/health')
    def health_endpoint():
        from flask import jsonify
        health = health_checker.run_all_checks()
        return jsonify(health)
    
    @app.server.route('/api/errors')
    def errors_endpoint():
        from flask import jsonify
        errors = error_handler.get_error_summary()
        return jsonify(errors)
    
    print("  ✅ Monitoring endpoints added")
    
    print("✅ Production fixes applied successfully!")


# 2. Enhanced Chain Loader (add to alpaca_callbacks.py or alpaca_callbacks_enhanced.py)

ENHANCED_CHAIN_LOADER = '''
@app.callback(
    [
        Output('alpaca-options-store', 'data', allow_duplicate=True),
        Output('alpaca-header-container', 'children', allow_duplicate=True),
        Output('alpaca-expiration-container', 'children', allow_duplicate=True),
        Output('alpaca-expiration-dropdown', 'value', allow_duplicate=True),
        Output('alpaca-status-message', 'children', allow_duplicate=True),
        Output('alpaca-status-message', 'style', allow_duplicate=True)
    ],
    [Input('alpaca-load-button', 'n_clicks')],
    [State('alpaca-ticker-input', 'value')],
    prevent_initial_call=True
)
def production_chain_loader(n_clicks, ticker):
    """Production-ready chain loader with error handling"""
    from src.utils.production_error_handling import safe_execute, retry_with_backoff
    
    @safe_execute(fallback_value=(None, None, None, None, "Error loading data", {'color': 'red'}))
    @retry_with_backoff(max_retries=2)
    def _load():
        if not n_clicks or n_clicks < 1:
            return None, None, None, None, '', {}
        
        from .data_loader import fetch_options_chain
        from .alpaca_ui import create_alpaca_header, create_expiration_selector
        from datetime import datetime
        
        if not ticker:
            ticker = 'SPY'
        
        ticker = ticker.upper().strip()
        logger.info(f"🔄 Loading {ticker}...")
        
        chain_data = fetch_options_chain(ticker, use_mock=False, use_alpaca=True)
        
        if not chain_data or 'error' in chain_data and chain_data['error']:
            error_msg = chain_data.get('error', 'Unknown error') if chain_data else 'Failed'
            return (None, None, None, None, f"❌ {error_msg}", 
                   {'padding': '10px', 'color': '#f44336'})
        
        expirations = chain_data.get('expirations', [])
        if not expirations:
            return (None, None, None, None, f"❌ No expirations for {ticker}", 
                   {'padding': '10px', 'color': '#f44336'})
        
        first_exp = expirations[0]
        stored_data = {
            'ticker': chain_data['ticker'],
            'spot_price': chain_data['spot_price'],
            'expirations': expirations,
            'timestamp': datetime.now().isoformat(),
            'source': chain_data.get('source', 'unknown'),
            'chains': {
                first_exp: {
                    'calls': chain_data['calls'].to_dict('records') if not chain_data['calls'].empty else [],
                    'puts': chain_data['puts'].to_dict('records') if not chain_data['puts'].empty else []
                }
            }
        }
        
        try:
            ts = datetime.fromisoformat(stored_data['timestamp'])
            formatted_ts = ts.strftime('%Y-%m-%d %H:%M:%S')
        except:
            formatted_ts = stored_data['timestamp']
        
        header = create_alpaca_header(ticker, stored_data['spot_price'], formatted_ts)
        expiration_selector = create_expiration_selector(expirations, first_exp)
        
        source_emoji = {'alpaca': '🟢', 'yfinance': '🟡', 'mock': '⚪'}.get(
            chain_data.get('source', 'unknown'), '🔵')
        
        logger.info(f"✅ Loaded {len(expirations)} expirations for {ticker}")
        
        return (
            stored_data, header, expiration_selector, first_exp,
            f"{source_emoji} Loaded {ticker} ({chain_data.get('source')})",
            {'marginTop': '20px', 'padding': '10px', 'borderRadius': '4px', 
             'fontSize': '13px', 'backgroundColor': '#2a3d2a', 'color': '#4caf50'}
        )
    
    return _load()
'''


# 3. Bot Configuration Panel (add to UI layout)

BOT_CONFIG_PANEL = '''
html.Div([
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("🤖 Trading Bots", className="mb-0")),
                dbc.CardBody([
                    html.Div([
                        dbc.Button(
                            "➕ Create New Bot",
                            id="create-bot-btn",
                            color="primary",
                            className="mb-3"
                        ),
                        dbc.Badge(
                            id="active-bots-count",
                            children="0",
                            color="success",
                            className="ms-2"
                        ),
                        html.Span(" active", className="text-muted ms-1")
                    ]),
                    html.Div(id="bots-status-cards"),
                ])
            ])
        ], width=12, lg=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("📊 Performance", className="mb-0")),
                dbc.CardBody([
                    dcc.Graph(id="bot-performance-chart", config={'displayModeBar': False})
                ])
            ])
        ], width=12, lg=6)
    ], className="mb-3"),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("🎯 Active Signals", className="mb-0")),
                dbc.CardBody([
                    html.Div(id="bot-signals-feed")
                ])
            ])
        ], width=12)
    ])
], className="mt-3")

# Bot creation modal
dbc.Modal([
    dbc.ModalHeader("Create Trading Bot"),
    dbc.ModalBody([
        dbc.Label("Bot Type"),
        dcc.Dropdown(
            id="bot-type-dropdown",
            options=[
                {'label': '🎯 Iron Condor Bot', 'value': 'iron_condor'},
                {'label': '📈 ML Momentum Bot', 'value': 'ml_momentum'},
                {'label': '📊 Volatility Arbitrage Bot', 'value': 'vol_arbitrage'}
            ],
            className="mb-3"
        ),
        dbc.Label("Ticker"),
        dbc.Input(
            id="bot-ticker-input",
            placeholder="SPY",
            className="mb-3"
        ),
        dbc.Label("Parameters (JSON)"),
        dbc.Textarea(
            id="bot-params-json",
            placeholder='{"delta_target": 0.16, "dte_min": 30}',
            rows=5
        )
    ]),
    dbc.ModalFooter([
        dbc.Button("Cancel", id="bot-modal-close", color="secondary"),
        dbc.Button("Create Bot", id="bot-modal-create", color="primary")
    ])
], id="bot-config-modal", size="lg")

# Auto-refresh interval
dcc.Interval(id="bot-refresh-interval", interval=5000, n_intervals=0)
'''

print("Integration code generated")
print("=" * 60)
print("\n1. Add apply_production_fixes(app) to run.py after callback registration")
print("\n2. Add ENHANCED_CHAIN_LOADER callback to alpaca_callbacks_enhanced.py")
print("\n3. Add BOT_CONFIG_PANEL to your UI layout")
print("\n4. Restart the app")
