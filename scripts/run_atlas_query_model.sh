#!/bin/bash
# Script to run the Qwen2.5-Coder-7B model fine-tuned on 10M Atlas Search queries
#
# Usage:
#   ./run_atlas_query_model.sh                    # Interactive mode
#   ./run_atlas_query_model.sh "your prompt"      # Single prompt mode

set -e

# Configuration
MODEL_NAME="qwen2.5-coder-7b"
CHECKPOINT_PATH="../models/qwen2.5-coder-7b-atlas-query-10m-phased/phase10"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Activate virtual environment
source "${SCRIPT_DIR}/../venv/bin/activate"

echo "========================================"
echo "Atlas Search Query Model - Qwen2.5-Coder-7B"
echo "========================================"
echo "Fine-tuned on 10M Atlas Search queries"
echo "Model checkpoint: phase10 (final)"
echo "========================================"
echo ""

# Check if a prompt was provided
if [ $# -eq 0 ]; then
    # No arguments - run in interactive mode
    echo "Starting in interactive mode..."
    echo ""
    python "${SCRIPT_DIR}/inference.py" \
        --model "$MODEL_NAME" \
        --checkpoint "$CHECKPOINT_PATH" \
        --interactive
else
    # Argument provided - run single prompt
    PROMPT="$1"
    echo "Running single prompt mode..."
    echo ""
    python "${SCRIPT_DIR}/inference.py" \
        --model "$MODEL_NAME" \
        --checkpoint "$CHECKPOINT_PATH" \
        --prompt "$PROMPT" \
        --max-new-tokens 512
fi
