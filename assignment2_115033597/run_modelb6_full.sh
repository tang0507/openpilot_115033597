#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODEL_DIR="$PROJECT_DIR/ModelB6"
PYTHON="$PROJECT_DIR/.venv-modelb6/bin/python"

export PYTHONPATH="${HOME}/openpilot"
export CUDA_VISIBLE_DEVICES="-1"
export TF_CPP_MIN_LOG_LEVEL="2"
export MPLBACKEND="Agg"
export B6_DATA_ROOT="$PROJECT_DIR/full_data"
export B6_BATCH_SIZE="2"
export B6_STEPS="20"
export B6_STEPS_VAL="10"
export B6_EPOCHS="60"
export B6_OSCG_MAX_FRAMES="0"
export B6_NO_PROMPT="1"

cd "$MODEL_DIR"
mkdir -p saved_model output

"$PYTHON" "$PROJECT_DIR/prepare_full_data.py"

"$PYTHON" serverB6.py --port 5557 > output/server-train-full.log 2>&1 &
TRAIN_PID=$!
"$PYTHON" serverB6.py --port 5558 --validation > output/server-val-full.log 2>&1 &
VAL_PID=$!

cleanup() {
  kill "$TRAIN_PID" "$VAL_PID" 2>/dev/null || true
  wait "$TRAIN_PID" "$VAL_PID" 2>/dev/null || true
}
trap cleanup EXIT

"$PYTHON" train_modelB6.py --port 5557 --port_val 5558 --no-prompt
"$PYTHON" simulatorB6.py
"$PYTHON" test_predictions.py
"$PYTHON" export_best_model.py
B6_MODEL_FILE="saved_model/B6Best.keras" B6_SIM_OUTPUT="output/B6SimBest.png" "$PYTHON" simulatorB6.py
B6_MODEL_FILE="saved_model/B6Best.keras" B6_Y_OUTPUT="output/B6YBest.png" "$PYTHON" test_predictions.py

echo "Full run complete:"
ls -lh saved_model/B6.keras saved_model/B6Best.keras saved_model/B6BW.hdf5 output/B6Loss.png output/B6Sim.png output/B6SimBest.png output/B6Y.png output/B6YBest.png
