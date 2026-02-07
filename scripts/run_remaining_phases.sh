#!/bin/bash
# Run phases 2-10 sequentially
# Each phase trains on 1M examples

set -e

MODEL="qwen2.5-coder-7b"
BASE_DATA_DIR="../training_data/chunks"
OUTPUT_BASE="../models/qwen2.5-coder-7b-atlas-index-10m-phased"
LOG_DIR="../logs"
STEPS_PER_PHASE=500
BATCH_SIZE=2

source ../venv/bin/activate

echo "========================================"
echo "PHASED TRAINING: Phases 2-10"
echo "========================================"
echo "Starting at: $(date)"
echo "========================================"

for PHASE in {2..10}; do
  CHUNK_FILE="${BASE_DATA_DIR}/atlas_search_index_10m_chunk$(printf "%02d" $PHASE).json"
  OUTPUT_DIR="${OUTPUT_BASE}/phase${PHASE}"
  LOG_FILE="${LOG_DIR}/phased_training_phase${PHASE}.log"

  echo ""
  echo "=== PHASE $PHASE/10 ==="
  echo "Started: $(date)"
  echo "Data: $CHUNK_FILE"
  echo "Output: $OUTPUT_DIR"
  echo "Log: $LOG_FILE"

  python finetune_qwen.py \
    --model "$MODEL" \
    --data-file "$CHUNK_FILE" \
    --max-steps "$STEPS_PER_PHASE" \
    --batch-size "$BATCH_SIZE" \
    --output-name "qwen2.5-coder-7b-atlas-index-10m-phased/phase${PHASE}" \
    > "$LOG_FILE" 2>&1

  echo "✅ Phase $PHASE complete at $(date)"
done

echo ""
echo "========================================"
echo "✅ ALL PHASES COMPLETE!"
echo "========================================"
echo "Finished at: $(date)"
echo "Total examples trained: 10,000,000"
echo "Final model: ${OUTPUT_BASE}/phase10"
echo "========================================"
