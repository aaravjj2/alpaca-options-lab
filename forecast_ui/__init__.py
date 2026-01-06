import os
"""
Shim package to expose local forecast UI under the name `forecast_ui`.
This makes imports like `forecast_ui.tabs.forecasts` resolve to
`alpaca-options-lab/src/ui/forecast/tabs/forecasts.py`.
"""
HERE = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = os.path.dirname(HERE)
SRC_FORECAST = os.path.join(APP_ROOT, 'src', 'ui', 'forecast')
if os.path.isdir(SRC_FORECAST):
    __path__.insert(0, SRC_FORECAST)
