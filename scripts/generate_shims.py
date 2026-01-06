"""Generate lightweight shim modules for names listed as missing in REQUIREMENTS_REPORT.md.

Usage: run from `alpaca-options-lab/` root:
    python3 scripts/generate_shims.py

This will create a top-level `.py` shim for each missing top-level name so
`import <name>` does not raise ModuleNotFoundError. Each shim first attempts
to re-export from `financial_dashboard` or `src` when available, else provides
an empty placeholder module namespace.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'REQUIREMENTS_REPORT.md'

def parse_missing():
    if not REPORT.exists():
        print('REQUIREMENTS_REPORT.md not found; run the scan first')
        return []
    data = REPORT.read_text(encoding='utf-8')
    section = False
    missing = []
    for line in data.splitlines():
        if line.strip().startswith('## Potentially missing'):
            section = True
            continue
        if section:
            if line.strip().startswith('## '):
                break
            if line.strip().startswith('- '):
                name = line.strip()[2:].strip()
                if name:
                    missing.append(name)
    return missing

SHIM_TMPL = '''"""Auto-generated shim for {name}

This module tries to re-export a vendored implementation from
`financial_dashboard` or `src`. If neither is available it provides
an empty placeholder to avoid ModuleNotFoundError during imports.
"""
try:
    # Try vendored package under financial_dashboard
    from financial_dashboard import {name} as _real  # type: ignore
    from financial_dashboard.{name} import *  # type: ignore
except Exception:
    try:
        from src import {name} as _real  # type: ignore
        from src.{name} import *  # type: ignore
    except Exception:
        # Minimal placeholder: module exists but defines nothing
        __all__ = []

'''

def main():
    missing = parse_missing()
    if not missing:
        print('No missing modules found in report.')
        return
    created = 0
    for name in missing:
        # only create simple shims for valid python identifiers
        if not name.isidentifier():
            continue
        shim_path = ROOT / f'{name}.py'
        if shim_path.exists():
            continue
        shim_path.write_text(SHIM_TMPL.format(name=name), encoding='utf-8')
        created += 1
    print(f'Created {created} shim files in {ROOT}')

if __name__ == '__main__':
    main()
