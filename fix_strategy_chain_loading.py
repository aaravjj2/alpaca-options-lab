"""
Fix Strategy Workspace Chain Loading Issue
===========================================
Diagnoses and fixes the callback wiring issue preventing chain data from loading
"""

import sys
from pathlib import Path

# Diagnostic script
DIAGNOSTIC_CODE = """
# Add to alpaca_callbacks_enhanced.py at the start of register_enhanced_callbacks

# PRIORITY FIX: Ensure alpaca-load-button triggers store update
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
def enhanced_unified_chain_loader(n_clicks, ticker):
    \"\"\"Unified chain loader - works across ALL workspaces\"\"\"
    if not n_clicks or n_clicks < 1:
        return None, None, None, None, '', {}
    
    try:
        from .data_loader import fetch_options_chain
        from .alpaca_ui import create_alpaca_header, create_expiration_selector
        from datetime import datetime
        import pandas as pd
        
        if not ticker:
            ticker = 'SPY'
        
        ticker = ticker.upper().strip()
        logger.info(f\"\ud83d\udee0\ufe0f ENHANCED LOADER: Fetching {ticker}...\")
        
        # Fetch data
        chain_data = fetch_options_chain(ticker, use_mock=False, use_alpaca=True)
        
        if not chain_data or 'error' in chain_data and chain_data['error']:
            error_msg = chain_data.get('error', 'Unknown error') if chain_data else 'Failed to fetch'
            return (
                None, None, None, None,
                f\"\u274c Error: {error_msg}\",
                {'marginTop': '20px', 'padding': '10px', 'borderRadius': '4px', 
                 'fontSize': '13px', 'backgroundColor': '#3d2a2a', 'color': '#f44336'}
            )
        
        expirations = chain_data.get('expirations', [])
        if not expirations:
            return (
                None, None, None, None,
                f\"\u274c No expirations for {ticker}\",
                {'marginTop': '20px', 'padding': '10px', 'borderRadius': '4px', 
                 'fontSize': '13px', 'backgroundColor': '#3d2a2a', 'color': '#f44336'}
            )
        
        # Build stored data structure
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
        
        # Create header
        try:
            ts = datetime.fromisoformat(stored_data['timestamp'])
            formatted_ts = ts.strftime('%Y-%m-%d %H:%M:%S')
        except:
            formatted_ts = stored_data['timestamp']
        
        header = create_alpaca_header(ticker, stored_data['spot_price'], formatted_ts)
        expiration_selector = create_expiration_selector(expirations, first_exp)
        
        source_emoji = {'alpaca': '\ud83d\udfe2', 'yfinance': '\ud83d\udfe1', 'mock': '\u26aa'}.get(
            chain_data.get('source', 'unknown'), '\ud83d\udd35'
        )
        
        logger.info(f\"\u2705 ENHANCED LOADER: Loaded {len(expirations)} expirations for {ticker}\")
        
        return (
            stored_data,
            header,
            expiration_selector,
            first_exp,
            f\"{source_emoji} Loaded {ticker} ({chain_data.get('source', 'unknown')})\",
            {'marginTop': '20px', 'padding': '10px', 'borderRadius': '4px', 
             'fontSize': '13px', 'backgroundColor': '#2a3d2a', 'color': '#4caf50'}
        )
        
    except Exception as e:
        logger.error(f\"\u274c ENHANCED LOADER ERROR: {e}\", exc_info=True)
        return (
            None, None, None, None,
            f\"\u274c Error: {str(e)}\",
            {'backgroundColor': '#3d2a2a', 'color': '#f44336'}
        )
"""

print("Fix code generated. Apply this to alpaca_callbacks_enhanced.py")
print("=" * 60)
print(DIAGNOSTIC_CODE)
