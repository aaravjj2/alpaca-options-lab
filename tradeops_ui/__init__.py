import os
"""
Shim package to expose local tradeops UI under the name `tradeops_ui`.
"""
HERE = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = os.path.dirname(HERE)
SRC_TRADEOPS = os.path.join(APP_ROOT, 'src', 'ui', 'tradeops')
if os.path.isdir(SRC_TRADEOPS):
    __path__.insert(0, SRC_TRADEOPS)
