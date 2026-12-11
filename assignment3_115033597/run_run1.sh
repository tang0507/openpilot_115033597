#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONPATH
export PYTHONNOUSERSITE=1
export PYGAME_HIDE_SUPPORT_PROMPT=1
export MPLBACKEND=Agg
export MPLCONFIGDIR="$PWD/output/.matplotlib"
mkdir -p output
.venv-run1/bin/python check_setup.py 2>&1 | tee output/setup_check.txt
.venv-run1/bin/python YoloPC.py --no-show 2>&1 | tee output/run1_console.txt
