#!/bin/bash
# Phased training script for Atlas Search Query dataset
# Trains on 10M query examples in 10 phases of 1M each

set -e

MODEL="qwen2.5-coder-7b"
BASE_DATA_DIR="../training_data/query_chunks"
OUTPUT_BASE="../models/qwen2.5-coder-7b-atlas-query-10m-phased"
LOG_DIR="../logs"
STEPS_PER_PHASE=500
BATCH_SIZE=2

source ../venv/bin/activate

echo "========================================"
echo "PHASED TRAINING: Atlas Search Queries"
echo "========================================"
echo "Starting at: $(date)"
echo "Dataset: 10M Atlas Search Query examples"
echo "Phases: 10 x 1M examples"
echo "========================================"

for PHASE in {1..10}; do
  CHUNK_FILE="${BASE_DATA_DIR}/atlas_search_query_10m_chunk$(printf "%02d" $PHASE).json"
  OUTPUT_DIR="${OUTPUT_BASE}/phase${PHASE}"
  LOG_FILE="${LOG_DIR}/query_training_phase${PHASE}.log"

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
    --output-name "qwen2.5-coder-7b-atlas-query-10m-phased/phase${PHASE}" \
    > "$LOG_FILE" 2>&1

  echo "✅ Phase $PHASE complete at $(date)"
done

echo ""
echo "========================================"
echo "✅ ALL QUERY PHASES COMPLETE!"
echo "========================================"
echo "Finished at: $(date)"
echo "Total query examples trained: 10,000,000"
echo "Final model: ${OUTPUT_BASE}/phase10"
echo "========================================"
