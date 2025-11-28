# Usage Examples

Quick reference for common tasks with the multi-model fine-tuning setup.

## Training Examples

### Train Qwen 2.5 Coder 7B (Default)
```bash
cd /root/qwen-code-finetune/scripts
source ../venv/bin/activate

python finetune_qwen.py \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500 \
  --batch-size 4
```

Output: `../models/qwen2.5-coder-7b-lora/`

### Train Qwen 2.5 Coder 14B
```bash
cd /root/qwen-code-finetune/scripts
source ../venv/bin/activate

python finetune_qwen.py \
  --model qwen3-8b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500 \
  --batch-size 4
```

Output: `../models/qwen3-8b-lora/`

### Train with Custom Output Name
```bash
python finetune_qwen.py \
  --model qwen3-8b \
  --data-file ../training_data/my_custom_data.json \
  --max-steps 300 \
  --output-name atlas-search-expert-v1
```

Output: `../models/atlas-search-expert-v1/`

## Testing Examples

### Test Single Model
```bash
cd /root/qwen-code-finetune/scripts
source ../venv/bin/activate

# Interactive mode
python inference.py --model-path ../models/qwen2.5-coder-7b-lora

# Single prompt
python inference.py \
  --model-path ../models/qwen3-8b-lora \
  --prompt "Create a search index for the 'users' collection"
```

### Compare Two Models
```bash
cd /root/qwen-code-finetune/scripts
source ../venv/bin/activate

python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts "Create a basic search index" "Index a numeric field"
```

### Compare with Test Prompts File
```bash
python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts-file ../test_prompts.json \
  --output ../comparison_results.json
```

## Complete Workflow: Train & Compare

### 1. Train Both Models
```bash
cd /root/qwen-code-finetune/scripts
source ../venv/bin/activate

# Train Qwen 2.5 Coder 7B
python finetune_qwen.py \
  --model qwen2.5-coder-7b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500 \
  --batch-size 4

# Train Qwen 2.5 Coder 14B
python finetune_qwen.py \
  --model qwen3-8b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500 \
  --batch-size 4
```

### 2. Compare Results
```bash
python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts-file ../test_prompts.json \
  --output ../comparison_results_$(date +%Y%m%d_%H%M%S).json
```

### 3. Review Results
```bash
# Pretty print the JSON
cat ../comparison_results_*.json | python -m json.tool

# Or open in your favorite editor
code ../comparison_results_*.json
```

## Training Different Versions

### Version 1: Quick Test
```bash
python finetune_qwen.py \
  --model qwen2.5-coder-7b \
  --data-file ../training_data/example_qa_pairs.json \
  --max-steps 20 \
  --output-name qwen7b-test-v1
```

### Version 2: With More Data
```bash
python finetune_qwen.py \
  --model qwen2.5-coder-7b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500 \
  --output-name qwen7b-full-v1
```

### Version 3: Fine-tuned Settings
```bash
python finetune_qwen.py \
  --model qwen3-8b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 1000 \
  --batch-size 2 \
  --learning-rate 1e-4 \
  --output-name qwen8b-optimized-v1
```

### Compare All Versions
```bash
python compare_models.py \
  --models \
    ../models/qwen7b-test-v1 \
    ../models/qwen7b-full-v1 \
    ../models/qwen8b-optimized-v1 \
  --prompts-file ../test_prompts.json \
  --output ../all_versions_comparison.json
```

## Advanced Use Cases

### A/B Testing with Different Temperatures
```bash
# Generate with low temperature (more deterministic)
python inference.py \
  --model-path ../models/qwen3-8b-lora \
  --prompt "Create a search index" \
  --max-tokens 1024

# Note: Temperature is controlled in the script, modify compare_models.py
# to experiment with different generation parameters
```

### Batch Evaluation
Create a script `batch_eval.sh`:
```bash
#!/bin/bash
cd /root/qwen-code-finetune/scripts
source ../venv/bin/activate

# Test on multiple prompt sets
for prompt_file in ../test_prompts*.json; do
  echo "Testing with $prompt_file"
  python compare_models.py \
    --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
    --prompts-file "$prompt_file" \
    --output "../results/$(basename $prompt_file .json)_comparison.json"
done
```

## Tips

### Quick Model Switching
Create aliases in your shell:
```bash
alias train-qwen7b='cd /root/qwen-code-finetune/scripts && source ../venv/bin/activate && python finetune_qwen.py --model qwen2.5-coder-7b'
alias train-qwen8b='cd /root/qwen-code-finetune/scripts && source ../venv/bin/activate && python finetune_qwen.py --model qwen3-8b'
alias compare-models='cd /root/qwen-code-finetune/scripts && source ../venv/bin/activate && python compare_models.py'
```

Usage:
```bash
train-qwen7b --data-file ../training_data/my_data.json --max-steps 500
train-qwen8b --data-file ../training_data/my_data.json --max-steps 500
compare-models --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora --prompts "Test prompt"
```

### Monitor Training
```bash
# In one terminal, start training
python finetune_qwen.py --model qwen3-8b --data-file ... --max-steps 1000

# In another terminal, watch GPU usage
watch -n 1 nvidia-smi
```

### Save Disk Space
After determining which model performs better, you can remove the other:
```bash
# Keep only the better model
rm -rf ../models/qwen2.5-coder-7b-lora  # If Qwen 2.5 Coder 14B is better
# or
rm -rf ../models/qwen3-8b-lora  # If Qwen 2.5 Coder 7B is better
```

## Troubleshooting

### List Available Models
```bash
ls -lah ../models/
```

### Check Model Size
```bash
du -sh ../models/*
```

Expected sizes:
- LoRA adapter: ~150-200MB per model
- Full checkpoints: Much larger (if saved)

### Test Without Comparison
```bash
# Test each model individually first
python inference.py --model-path ../models/qwen2.5-coder-7b-lora --prompt "Test"
python inference.py --model-path ../models/qwen3-8b-lora --prompt "Test"
```

### Verify Training Completed
```bash
# Check for adapter_model.safetensors
ls -lh ../models/qwen2.5-coder-7b-lora/adapter_model.safetensors
ls -lh ../models/qwen3-8b-lora/adapter_model.safetensors
```
