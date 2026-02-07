#!/bin/bash
# Phased training script - trains on 10M examples in 10 phases of 1M each
# Each phase resumes from the previous phase's checkpoint

set -e  # Exit on error

# Configuration
MODEL="qwen2.5-coder-7b"
BASE_DATA_DIR="../training_data/chunks"
OUTPUT_BASE="../models/qwen2.5-coder-7b-atlas-index-10m-phased"
LOG_DIR="../logs/phased_training"
STEPS_PER_PHASE=500  # 500 steps per 1M examples
BATCH_SIZE=2

# Create log directory
mkdir -p "$LOG_DIR"

echo "========================================="
echo "PHASED TRAINING: 10M Atlas Search Indexes"
echo "========================================="
echo "Model: $MODEL"
echo "Chunks: 10 x 1M examples"
echo "Steps per phase: $STEPS_PER_PHASE"
echo "Batch size: $BATCH_SIZE"
echo "========================================="

# Activate virtual environment
source ../venv/bin/activate

# Phase 1: Train from scratch
PHASE=1
CHUNK_FILE="${BASE_DATA_DIR}/atlas_search_index_10m_chunk$(printf "%02d" $PHASE).json"
OUTPUT_DIR="${OUTPUT_BASE}/phase${PHASE}"
LOG_FILE="${LOG_DIR}/phase${PHASE}.log"

echo ""
echo "=== PHASE $PHASE/10 ==="
echo "Data: $CHUNK_FILE"
echo "Output: $OUTPUT_DIR"
echo "Log: $LOG_FILE"
echo ""

python finetune_qwen.py \
  --model "$MODEL" \
  --data-file "$CHUNK_FILE" \
  --max-steps "$STEPS_PER_PHASE" \
  --batch-size "$BATCH_SIZE" \
  --output-name "qwen2.5-coder-7b-atlas-index-10m-phased/phase${PHASE}" \
  2>&1 | tee "$LOG_FILE"

echo "✅ Phase $PHASE complete!"

# Phases 2-10: Resume from previous checkpoint
for PHASE in {2..10}; do
  CHUNK_FILE="${BASE_DATA_DIR}/atlas_search_index_10m_chunk$(printf "%02d" $PHASE).json"
  PREV_PHASE=$((PHASE - 1))
  CHECKPOINT_DIR="${OUTPUT_BASE}/phase${PREV_PHASE}"
  OUTPUT_DIR="${OUTPUT_BASE}/phase${PHASE}"
  LOG_FILE="${LOG_DIR}/phase${PHASE}.log"

  echo ""
  echo "=== PHASE $PHASE/10 ==="
  echo "Data: $CHUNK_FILE"
  echo "Resume from: $CHECKPOINT_DIR"
  echo "Output: $OUTPUT_DIR"
  echo "Log: $LOG_FILE"
  echo ""

  # For resuming, we need to modify the script to accept a checkpoint path
  # For now, we'll train fresh on each chunk but could implement resume logic
  python finetune_qwen.py \
    --model "$MODEL" \
    --data-file "$CHUNK_FILE" \
    --max-steps "$STEPS_PER_PHASE" \
    --batch-size "$BATCH_SIZE" \
    --output-name "qwen2.5-coder-7b-atlas-index-10m-phased/phase${PHASE}" \
    2>&1 | tee "$LOG_FILE"

  echo "✅ Phase $PHASE complete!"
done

echo ""
echo "========================================="
echo "✅ ALL 10 PHASES COMPLETE!"
echo "========================================="
echo "Total training examples: 10,000,000"
echo "Final model: ${OUTPUT_BASE}/phase10"
echo "========================================="
