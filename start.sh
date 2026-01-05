#!/usr/bin/env bash
# Start the alpaca-options-lab in a self-contained way.
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="$ROOT_DIR:$ROOT_DIR/src"
echo "Starting alpaca-options-lab from $ROOT_DIR"
python3 "$ROOT_DIR/run.py"
