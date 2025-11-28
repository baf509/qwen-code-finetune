# Configuration Files

This directory contains all YAML configuration files for the modular fine-tuning framework.

## Files

### `models.yaml`
**Purpose**: Model registry defining all available models

**When to edit**:
- Adding a new model from HuggingFace
- Changing model defaults (batch size, context length)
- Adding alternative models (DeepSeek, Llama, etc.)

**Example**:
```yaml
my-new-model:
  hf_name: "organization/model-name"
  type: code-specialized  # or 'base'
  params: 7B
  context_length: 4096
  description: "Description of the model"
  recommended_batch_size: 4
```

### `tasks.yaml`
**Purpose**: Task definitions for different fine-tuning objectives

**When to edit**:
- Adding a new task (e.g., code review, bug fixing)
- Modifying task system prompts
- Changing evaluation metrics for a task
- Updating dataset locations

**Example**:
```yaml
my_new_task:
  name: "My New Task"
  description: "What this task does"
  system_prompt: "You are a helpful assistant specialized in..."
  dataset_format: "instruction"
  output_type: "json"  # or 'code', 'text'
  evaluation_metrics:
    - json_validity
    - custom_metric
  datasets_dir: "datasets/my_new_task"
  benchmarks_dir: "benchmarks"
```

### `training_profiles.yaml`
**Purpose**: Pre-configured training hyperparameters

**When to edit**:
- Creating custom training configurations
- Adjusting default training settings
- Adding quick test profiles for specific use cases

**Example**:
```yaml
my_profile:
  description: "Custom training configuration"
  max_steps: 1000
  batch_size: 4
  gradient_accumulation_steps: 4
  learning_rate: 1e-4
  warmup_steps: 50
  logging_steps: 1
  save_steps: 50
  eval_steps: 100  # or null
```

**Available profiles**:
- `quick_test` - 20 steps, fast validation
- `standard` - 500 steps, regular training
- `extensive` - 2000 steps, better results
- `custom_fast` - 300 steps, larger batch
- `production` - 5000 steps, best quality

### `evaluation.yaml`
**Purpose**: Evaluation metrics and benchmark definitions

**When to edit**:
- Adding new evaluation metrics
- Creating benchmark suites
- Configuring comparison settings

**Example**:
```yaml
metrics:
  my_metric:
    description: "What this metric measures"
    weight: 1.0
    critical: true  # or false

benchmarks:
  my_benchmark:
    file: "benchmarks/my_benchmark.json"
    description: "Benchmark description"
    task: "task_name"
```

## Usage

### Load in Python

```python
from core import ConfigLoader

loader = ConfigLoader()

# Load all models
models = loader.load_models()

# Load specific config
tasks = loader.load_tasks()
profiles = loader.load_training_profiles()

# Get specific value using dot notation
batch_size = loader.get('training_profiles', 'profiles.standard.batch_size')
```

### Use in Training

```bash
# Use a model from models.yaml
python train_unified.py --model qwen2.5-coder-7b ...

# Use a task from tasks.yaml
python train_unified.py --task atlas_search_index ...

# Use a profile from training_profiles.yaml
python train_unified.py --profile standard ...
```

## Best Practices

### 1. Model Names
- Use lowercase with hyphens: `qwen2.5-coder-7b`
- Include model family and size: `deepseek-coder-7b`
- Be consistent with naming conventions

### 2. Task Names
- Use lowercase with underscores: `atlas_search_index`
- Be descriptive: `mql_aggregation_pipeline`
- Match directory names

### 3. Profile Names
- Use lowercase with underscores: `quick_test`
- Indicate purpose: `production`, `debug`
- Document the use case in description

### 4. Version Control
- Commit config changes separately
- Document why changes were made
- Test after modifying configs

### 5. Comments
- YAML supports comments with `#`
- Document complex configurations
- Explain non-obvious choices

## Validation

Test your configuration changes:

```bash
# Run the test suite
python3 test_phase1.py

# Validate specific config
python3 -c "from core import ConfigLoader; loader = ConfigLoader(); print(loader.validate_model('your-model'))"
```

## Common Tasks

### Add a New Model

1. Edit `models.yaml`
2. Add entry under `models:` section
3. Test: `python3 test_phase1.py`
4. Use: `--model your-model-name`

### Add a New Training Profile

1. Edit `training_profiles.yaml`
2. Add entry under `profiles:` section
3. Test with quick run
4. Use: `--profile your-profile-name`

### Modify a Task

1. Edit `tasks.yaml`
2. Update task configuration
3. Ensure datasets exist in `datasets_dir`
4. Test with training script

## Troubleshooting

### "Config file not found"
- Check you're in the project root
- Verify file exists in `config/` directory
- Check file extension is `.yaml`

### "Invalid YAML syntax"
- Use a YAML validator
- Check indentation (use spaces, not tabs)
- Ensure quotes match

### "Model/Task not found"
- Check spelling in YAML file
- Ensure key exists under `models:`/`tasks:` section
- Run test suite to verify

## Examples

See the existing configuration files for examples of:
- Multiple model architectures (Qwen, DeepSeek)
- Different task types (index, query, mql)
- Various training profiles (quick to production)
- Comprehensive metric definitions

## Schema

While there's no strict schema enforcement, follow these patterns:

**models.yaml**:
```yaml
models:
  model-id:
    hf_name: "required"
    type: "required"
    params: "required"
    context_length: number
    description: "recommended"
    recommended_batch_size: number
```

**tasks.yaml**:
```yaml
tasks:
  task_id:
    name: "required"
    description: "required"
    system_prompt: "required"
    dataset_format: "required"
    output_type: "required"
    evaluation_metrics: [list]
    datasets_dir: "required"
```

**training_profiles.yaml**:
```yaml
profiles:
  profile_name:
    description: "required"
    max_steps: number
    batch_size: number
    gradient_accumulation_steps: number
    learning_rate: number
    warmup_steps: number
    logging_steps: number
    save_steps: number
    eval_steps: number or null
```

## Further Reading

- **QUICK_REFERENCE.md** - Quick command reference
- **PHASE1_IMPLEMENTATION.md** - Full technical documentation
- **core/config_loader.py** - Implementation details
