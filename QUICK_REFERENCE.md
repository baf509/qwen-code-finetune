# Quick Reference Guide - Phase 1 Modular Architecture

## Installation & Setup

```bash
# Install dependencies (if needed)
pip install pyyaml

# Test the implementation
python3 test_phase1.py
```

## Command Cheat Sheet

### Training Commands

```bash
# Navigate to scripts folder
cd /root/qwen-code-finetune/scripts
source ../venv/bin/activate

# Basic training (standard profile, 500 steps)
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile standard

# Quick test (20 steps, ~5 minutes)
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile quick_test

# Production training (5000 steps, ~4-8 hours)
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile production

# Custom parameters
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile standard \
  --max-steps 1000 \
  --batch-size 8 \
  --learning-rate 1e-4 \
  --output-name my-model-v1
```

### Old Scripts (Still Work)

```bash
# Original training script
python finetune_qwen.py \
  --model qwen2.5-coder-7b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500

# Inference
python inference.py --model-path ../models/qwen2.5-coder-7b-lora

# Comparison
python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts-file ../test_prompts.json
```

## Configuration Files

### Available Models (`config/models.yaml`)

- `qwen2.5-coder-7b` - Code-specialized 7B (default, recommended)
- `qwen3-8b` - General purpose 8B
- `qwen2.5-coder-14b` - Larger code model
- `qwen2.5-coder-32b` - Largest code model
- `deepseek-coder-7b` - Alternative code model

### Available Tasks (`config/tasks.yaml`)

- `atlas_search_index` - Generate Atlas Search index definitions
- `atlas_search_query` - Generate Atlas Search queries (Phase 2)
- `mql_query` - Generate MQL queries (Phase 2)

### Training Profiles (`config/training_profiles.yaml`)

| Profile | Steps | Time | Use Case |
|---------|-------|------|----------|
| `quick_test` | 20 | 5-10 min | Testing setup |
| `standard` | 500 | 30-60 min | Regular training |
| `extensive` | 2000 | 2-4 hours | Better results |
| `custom_fast` | 300 | 20-30 min | Fast iteration |
| `production` | 5000 | 4-8 hours | Best quality |

## Python API

### ConfigLoader

```python
from core import ConfigLoader

loader = ConfigLoader()

# List configs
print(loader.list_configs())

# Load specific config
models = loader.load_models()
tasks = loader.load_tasks()
profiles = loader.load_training_profiles()

# Get specific value
batch_size = loader.get('training_profiles', 'profiles.standard.batch_size')

# Validate
if loader.validate_model('qwen2.5-coder-7b'):
    print("Model exists!")
```

### ModelRegistry

```python
from core import ModelRegistry

registry = ModelRegistry()

# List models
models = registry.list_models()

# Get model info
info = registry.get_model_info('qwen2.5-coder-7b')
print(info['hf_name'])  # Qwen/Qwen2.5-Coder-7B-Instruct

# Load model (doesn't actually load in example)
# model, tokenizer = registry.load_model('qwen2.5-coder-7b')
# model = registry.apply_lora(model)
```

### DatasetManager

```python
from core import DatasetManager

manager = DatasetManager()

# List datasets
datasets = manager.list_datasets()

# Load dataset
dataset = manager.load_dataset('atlas_search_index', 'combined_training_data_10k.json')

# Validate
validation = manager.validate_dataset(dataset, 'atlas_search_index')
print(validation['valid'], validation['format'])

# Format for training
formatted = manager.format_for_training(dataset, 'atlas_search_index')
```

## Common Tasks

### Add a New Model

1. Edit `config/models.yaml`
2. Add model entry:
   ```yaml
   my-model:
     hf_name: "org/model-name"
     type: code-specialized
     params: 7B
     context_length: 2048
     description: "My model"
     recommended_batch_size: 4
   ```
3. Use it: `--model my-model`

### Add a New Training Profile

1. Edit `config/training_profiles.yaml`
2. Add profile entry:
   ```yaml
   my_profile:
     description: "My custom profile"
     max_steps: 1000
     batch_size: 4
     gradient_accumulation_steps: 4
     learning_rate: 1e-4
     warmup_steps: 50
     logging_steps: 1
     save_steps: 50
     eval_steps: null
   ```
3. Use it: `--profile my_profile`

### Train Multiple Models

```bash
# Train Qwen 2.5 Coder 7B
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile standard \
  --output-name qwen7b-v1

# Train Qwen3-8B
python train_unified.py \
  --task atlas_search_index \
  --model qwen3-8b \
  --dataset combined_training_data_10k.json \
  --profile standard \
  --output-name qwen8b-v1

# Compare them (using old script)
cd ../
python scripts/compare_models.py \
  --models models/atlas_search_index/qwen7b-v1 models/atlas_search_index/qwen8b-v1 \
  --prompts-file test_prompts.json
```

## Directory Structure

```
qwen-code-finetune/
├── config/                     # ← Configuration files
│   ├── models.yaml
│   ├── tasks.yaml
│   ├── training_profiles.yaml
│   └── evaluation.yaml
│
├── core/                       # ← Core modules
│   ├── config_loader.py
│   ├── model_registry.py
│   └── dataset_manager.py
│
├── scripts/
│   ├── train_unified.py       # ← NEW: Use this for training
│   ├── finetune_qwen.py       # Old script (still works)
│   ├── inference.py
│   └── compare_models.py
│
├── training_data/             # Dataset files
├── models/                    # Saved models
│   └── atlas_search_index/   # Organized by task
│
├── test_phase1.py            # ← Test the implementation
└── PHASE1_IMPLEMENTATION.md  # Full documentation
```

## Troubleshooting

### Import Errors

```bash
# Make sure you're in the project root
cd /root/qwen-code-finetune

# Run scripts from the scripts directory
cd scripts
python train_unified.py ...
```

### Model Not Found

```bash
# List available models
python3 -c "from core import ModelRegistry; print(ModelRegistry().list_models())"
```

### Dataset Not Found

```bash
# List available datasets
python3 -c "from core import DatasetManager; print(DatasetManager().list_datasets())"
```

### Configuration Errors

```bash
# Test configurations
python3 test_phase1.py
```

## What's Next?

### Phase 2 - Task Implementations
- Create `AtlasSearchIndexTask` class
- Create `AtlasSearchQueryTask` class
- Create `MQLQueryTask` class
- Create datasets for new tasks

### Phase 3 - Advanced Features
- Multi-model comparison (3+ models)
- Automated benchmarking
- HTML report generation
- Experiment tracking

## Help

- Full documentation: `PHASE1_IMPLEMENTATION.md`
- Test implementation: `python3 test_phase1.py`
- Original docs: `README.md`, `QUICK_START.md`, `MODEL_COMPARISON.md`
