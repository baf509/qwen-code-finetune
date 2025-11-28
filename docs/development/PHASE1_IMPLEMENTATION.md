# Phase 1: Core Infrastructure Implementation

This document describes the Phase 1 implementation of the modular architecture for the Qwen fine-tuning framework.

## What's New

### 1. Configuration System (`config/`)

All configuration is now managed via YAML files:

- **`models.yaml`**: Model registry defining all available models
- **`tasks.yaml`**: Task definitions (atlas_search_index, atlas_search_query, mql_query)
- **`training_profiles.yaml`**: Pre-configured training profiles (quick_test, standard, extensive, etc.)
- **`evaluation.yaml`**: Evaluation metrics and benchmark definitions

### 2. Core Modules (`core/`)

Reusable components for model management and dataset handling:

- **`ConfigLoader`**: Load and manage YAML configurations
- **`ModelRegistry`**: Centralized model loading and management
- **`DatasetManager`**: Dataset loading, validation, and formatting

### 3. Task System (`tasks/`)

Extensible task framework:

- **`BaseTask`**: Abstract base class for all tasks
- Future task implementations will inherit from this base

### 4. Unified Training Script

**`scripts/train_unified.py`**: New training script that uses the modular architecture

## Directory Structure

```
qwen-code-finetune/
├── config/                          # YAML configuration files
│   ├── models.yaml                  # Model registry
│   ├── tasks.yaml                   # Task definitions
│   ├── training_profiles.yaml       # Training profiles
│   └── evaluation.yaml              # Evaluation config
│
├── core/                            # Core reusable modules
│   ├── __init__.py
│   ├── config_loader.py            # Config management
│   ├── model_registry.py           # Model loading
│   └── dataset_manager.py          # Dataset handling
│
├── tasks/                           # Task-specific modules
│   ├── __init__.py
│   └── base_task.py                # Base task class
│
├── scripts/                         # Training scripts
│   ├── train_unified.py            # NEW: Unified training
│   ├── finetune_qwen.py            # Old script (still works)
│   ├── inference.py
│   ├── compare_models.py
│   └── prepare_dataset.py
│
├── benchmarks/                      # Evaluation benchmarks
├── experiments/                     # Experiment tracking
├── reports/                         # Generated reports
│   ├── html/
│   ├── json/
│   └── charts/
│
└── (existing directories)
    ├── training_data/
    ├── models/
    ├── outputs/
    └── venv/
```

## Usage Examples

### Basic Training

Train with the new unified script:

```bash
cd scripts
source ../venv/bin/activate

# Train Qwen 2.5 Coder 7B on Atlas Search indexes
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile standard
```

### Quick Test

```bash
# Quick 20-step test run
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile quick_test
```

### Extensive Training

```bash
# Production-quality training
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile extensive
```

### Custom Output Name

```bash
python train_unified.py \
  --task atlas_search_index \
  --model qwen3-8b \
  --dataset combined_training_data_10k.json \
  --profile standard \
  --output-name atlas-search-v2
```

### Override Training Parameters

```bash
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile standard \
  --max-steps 1000 \
  --batch-size 8 \
  --learning-rate 1e-4
```

## Configuration Examples

### Adding a New Model

Edit `config/models.yaml`:

```yaml
models:
  my-custom-model:
    hf_name: "organization/model-name"
    type: code-specialized
    params: 7B
    context_length: 4096
    description: "My custom model for fine-tuning"
    recommended_batch_size: 4
```

### Adding a New Training Profile

Edit `config/training_profiles.yaml`:

```yaml
profiles:
  my_profile:
    description: "Custom training configuration"
    max_steps: 1000
    batch_size: 4
    gradient_accumulation_steps: 4
    learning_rate: 1e-4
    warmup_steps: 50
    logging_steps: 1
    save_steps: 50
    eval_steps: 100
```

### Adding a New Task

Edit `config/tasks.yaml`:

```yaml
tasks:
  my_new_task:
    name: "My New Task"
    description: "Description of the task"
    system_prompt: "You are a helpful coding assistant."
    dataset_format: "instruction"
    output_type: "json"
    evaluation_metrics:
      - json_validity
      - custom_metric
    datasets_dir: "datasets/my_new_task"
    benchmarks_dir: "benchmarks"
```

## Python API Usage

### Using ConfigLoader

```python
from core import ConfigLoader

loader = ConfigLoader()

# Load models config
models = loader.load_models()
print("Available models:", list(models['models'].keys()))

# Get specific value
batch_size = loader.get('training_profiles', 'profiles.standard.batch_size')
print(f"Standard batch size: {batch_size}")

# Validate
if loader.validate_model('qwen2.5-coder-7b'):
    print("Model exists!")
```

### Using ModelRegistry

```python
from core import ModelRegistry

registry = ModelRegistry()

# List available models
print("Models:", registry.list_models())

# Load a model
model, tokenizer = registry.load_model('qwen2.5-coder-7b')

# Apply LoRA
model = registry.apply_lora(model, r=16, alpha=16)

# Prepare for inference
model = registry.prepare_for_inference(model)
```

### Using DatasetManager

```python
from core import DatasetManager

manager = DatasetManager()

# List datasets
print("Datasets:", manager.list_datasets())

# Load dataset
dataset = manager.load_dataset('atlas_search_index', 'combined_training_data_10k.json')

# Validate dataset
validation = manager.validate_dataset(dataset, 'atlas_search_index')
print("Valid:", validation['valid'])
print("Format:", validation['format'])

# Format for training
dataset = manager.format_for_training(dataset, 'atlas_search_index')
```

## Testing the Implementation

### 1. Test ConfigLoader

```bash
cd /root/qwen-code-finetune
source venv/bin/activate
python3 core/config_loader.py
```

### 2. Test ModelRegistry

```bash
python3 core/model_registry.py
```

### 3. Test DatasetManager

```bash
python3 core/dataset_manager.py
```

### 4. Run Training Test

```bash
cd scripts
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile quick_test
```

## Benefits of the New Structure

### 1. **Modularity**
- Reusable components across different scripts
- Easy to extend with new models and tasks

### 2. **Configuration Management**
- All settings in YAML files (no code changes needed)
- Easy to add new models, tasks, and profiles

### 3. **Consistency**
- Standardized interfaces for models and datasets
- Unified validation and error handling

### 4. **Scalability**
- Easy to add new tasks (atlas_search_query, mql_query)
- Simple to support new model architectures

### 5. **Maintainability**
- Clear separation of concerns
- Better code organization
- Easier debugging and testing

## Migration Path

### Old vs New

**Old way (still works):**
```bash
python finetune_qwen.py \
  --model qwen2.5-coder-7b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500
```

**New way:**
```bash
python train_unified.py \
  --task atlas_search_index \
  --model qwen2.5-coder-7b \
  --dataset combined_training_data_10k.json \
  --profile standard
```

### Gradual Migration

You can:
1. Keep using old scripts while learning the new system
2. Run both in parallel to compare
3. Migrate script-by-script as comfortable

## Next Steps

### Immediate
1. Test the new unified training script
2. Add any missing models to `config/models.yaml`
3. Create custom training profiles as needed

### Short-term (Phase 2)
1. Implement task-specific classes (AtlasSearchIndexTask, etc.)
2. Add atlas_search_query and mql_query tasks
3. Create datasets for new tasks

### Long-term
1. Implement evaluation system
2. Add experiment tracking
3. Build reporting and visualization tools

## Backward Compatibility

All existing scripts still work:
- `finetune_qwen.py` ✅
- `inference.py` ✅
- `compare_models.py` ✅
- `prepare_dataset.py` ✅

The new modular system is additive, not replacing!

## Support

For questions or issues:
1. Check this documentation
2. Review the YAML config files
3. Look at example usage in Python modules
4. Review the unified training script

---

**Phase 1 Status**: ✅ Complete

**Ready for**: Testing and Phase 2 development
