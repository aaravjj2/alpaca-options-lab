import os
"""
Shim package to expose local research UI under the name `research_ui`.
"""
HERE = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = os.path.dirname(HERE)
SRC_RESEARCH = os.path.join(APP_ROOT, 'src', 'ui', 'research')
if os.path.isdir(SRC_RESEARCH):
    __path__.insert(0, SRC_RESEARCH)
