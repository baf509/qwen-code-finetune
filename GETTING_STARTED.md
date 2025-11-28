# Getting Started with Qwen Fine-Tuning Framework

Complete guide to using this modular fine-tuning framework for Qwen models with task-specific validation and IR benchmarking.

---

## Table of Contents

1. [Installation](#installation)
2. [Module 1: Model Fine-Tuning](#module-1-model-fine-tuning)
   - [Available Models](#available-models)
   - [Downloading Models](#downloading-models)
   - [Testing Inference](#testing-inference)
   - [Training Models](#training-models)
   - [Comparing Models](#comparing-models)
3. [Module 2: IR Benchmarks](#module-2-ir-benchmarks)
   - [Setup](#setup)
   - [Usage](#usage)
4. [Project Structure](#project-structure)
5. [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites

- Python 3.10+
- CUDA-compatible GPU (for training)
- 16GB+ RAM recommended

### Setup

```bash
# Clone the repository
git clone https://github.com/baf509/qwen-code-finetune.git
cd qwen-code-finetune

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install unsloth
pip install -r requirements.txt
```

---

## Module 1: Model Fine-Tuning

### Available Models

The framework supports multiple Qwen model variants:

| Model ID | Size | Description | Status |
|----------|------|-------------|--------|
| `qwen2.5-coder-7b` | 7B | Qwen2.5 Coder (default) | ✅ Tested |
| `qwen2.5-coder-14b` | 14B | Qwen2.5 Coder | ✅ Available |
| `qwen2.5-coder-32b` | 32B | Qwen2.5 Coder | ✅ Available |
| `qwen2.5-7b` | 7B | Qwen2.5 Base | ✅ Available |
| `qwen2.5-14b` | 14B | Qwen2.5 Base | ✅ Available |
| `qwen2.5-32b` | 32B | Qwen2.5 Base | ✅ Available |
| `qwen3-8b` | 8B | Qwen3 | ✅ Tested |

### Downloading Models

Models are automatically downloaded on first use. You can also pre-download:

#### Example 1: Download Qwen2.5-Coder-7B (Default)

```bash
source venv/bin/activate
python scripts/inference.py --model qwen2.5-coder-7b --prompt "Test"
```

First run will download the model (~4-8GB depending on model size).

#### Example 2: Download Qwen2.5-Coder-32B

```bash
python scripts/inference.py --model qwen2.5-coder-32b --prompt "Test"
```

#### Example 3: Check Available Models

```python
from core.model_registry import ModelRegistry

registry = ModelRegistry()
models = registry.list_models()

for model_id, info in models.items():
    print(f"{model_id}: {info['huggingface_id']}")
```

### Testing Inference

Test a model before fine-tuning:

#### Example 1: Basic Inference

```bash
python scripts/inference.py \
    --model qwen2.5-coder-7b \
    --prompt "Generate a MongoDB aggregation pipeline to find users who registered in the last 30 days"
```

#### Example 2: Inference with Custom Max Length

```bash
python scripts/inference.py \
    --model qwen2.5-coder-7b \
    --prompt "Explain how Atlas Search works" \
    --max-new-tokens 500
```

#### Example 3: Test Fine-Tuned Model

```bash
python scripts/inference.py \
    --model qwen2.5-coder-7b \
    --checkpoint models/qwen2.5-coder-7b_atlas_search_index_final \
    --prompt "Create an Atlas Search index for text search on title and description fields"
```

### Training Models

The framework supports task-specific fine-tuning with validation.

#### Example 1: Quick Training (Development)

```bash
python scripts/train_unified.py \
    --task atlas_search_index \
    --model qwen2.5-coder-7b \
    --dataset combined_training_data_10k.json \
    --profile quick_test
```

**Training Profiles**:
- `quick_test`: 20 steps, batch size 2 (for testing)
- `development`: 100 steps, batch size 4
- `production`: 500+ steps, batch size 8

#### Example 2: Production Training

```bash
python scripts/train_unified.py \
    --task atlas_search_index \
    --model qwen2.5-coder-7b \
    --dataset combined_training_data_10k.json \
    --profile production \
    --max-steps 1000 \
    --batch-size 8
```

#### Example 3: Train Qwen2.5-Coder-32B

```bash
python scripts/train_unified.py \
    --task atlas_search_query \
    --model qwen2.5-coder-32b \
    --dataset combined_training_data_10k.json \
    --profile production \
    --max-steps 500
```

**Note**: Larger models (32B) require more VRAM. Use smaller batch sizes if you encounter OOM errors.

#### Example 4: Custom Task Configuration

```bash
python scripts/train_unified.py \
    --task mql_query \
    --model qwen2.5-7b \
    --dataset your_custom_data.json \
    --max-steps 300 \
    --batch-size 4 \
    --learning-rate 2e-5
```

#### Training Output

Training produces:
- **Model checkpoint**: `models/{model}_{task}_final/`
- **Evaluation results**: `outputs/{model}_{task}_evaluation.json`
- **Training report**: `reports/{model}_{task}_report.md`

### Comparing Models

Compare multiple fine-tuned models:

#### Example 1: Compare Two Checkpoints

```bash
python scripts/compare_models.py \
    --model1 models/qwen2.5-coder-7b_atlas_search_index_final \
    --model2 models/qwen2.5-coder-7b_atlas_search_query_final \
    --test-data training_data/combined_training_data_10k.json \
    --output-file comparison_results.md
```

#### Example 2: Compare Different Model Sizes

```bash
python scripts/compare_models.py \
    --model1 models/qwen2.5-coder-7b_atlas_search_index_final \
    --model2 models/qwen2.5-coder-32b_atlas_search_index_final \
    --test-data training_data/test_set.json
```

---

## Module 2: IR Benchmarks

Independent module for evaluating Atlas Search query quality using Information Retrieval benchmarks.

### Setup

#### Step 1: Install Dependencies

```bash
pip install pymongo  # Required for MongoDB Atlas
```

#### Step 2: Create MongoDB Atlas Cluster

1. Go to https://cloud.mongodb.com
2. Create a free cluster
3. Get connection string
4. Whitelist your IP

#### Step 3: Download Benchmark Data

See [DOWNLOAD_MSLR_INSTRUCTIONS.md](docs/ir_benchmarks/DOWNLOAD_MSLR_INSTRUCTIONS.md) for detailed instructions.

```bash
# Download MSLR-WEB10K from Microsoft Research
# Place in: ir_benchmarks/datasets/mslr-web10k/
```

### Usage

#### Example 1: Basic Evaluation

```python
from ir_benchmarks import IREvaluationPipeline

# Initialize with MongoDB Atlas connection
pipeline = IREvaluationPipeline(
    benchmark_name="mslr-web10k",
    benchmark_data_dir="ir_benchmarks/datasets/mslr-web10k/Fold1",
    connection_string="mongodb+srv://user:pass@cluster.mongodb.net/",
    database_name="ir_benchmark_db",
    collection_name="documents"
)

# Load benchmark (auto-loads to MongoDB if not present)
pipeline.load_benchmark()

# Generate queries
queries = pipeline.generate_queries(max_queries=100)

# Execute and evaluate
pipeline.execute_queries(queries)
metrics = pipeline.evaluate_results()

print(f"NDCG@10: {metrics['ndcg@10']:.4f}")
print(f"MAP: {metrics['MAP']:.4f}")
```

#### Example 2: Compare Query Strategies

```python
from ir_benchmarks import ModelComparator

comparator = ModelComparator(output_dir="comparison_results")

# Evaluate strategy 1
pipeline1 = IREvaluationPipeline(...)  # Basic text search
metrics1 = pipeline1.run_full_pipeline(max_queries=100)
comparator.add_model_results("Basic Text", metrics1)

# Evaluate strategy 2
pipeline2 = IREvaluationPipeline(...)  # Fuzzy search
metrics2 = pipeline2.run_full_pipeline(max_queries=100)
comparator.add_model_results("Fuzzy Search", metrics2)

# Compare
comparison = comparator.compare_models()
comparator.save_comparison("strategy_comparison.json")
```

For complete IR benchmarks documentation, see [IR_BENCHMARKS_README.md](docs/ir_benchmarks/README.md).

---

## Project Structure

```
qwen-code-finetune/
├── README.md                          # Main project overview
├── GETTING_STARTED.md                 # This file
├── DEVELOPMENT_HISTORY.md             # Phase implementation history
│
├── core/                              # Core fine-tuning framework
│   ├── config_loader.py              # Configuration management
│   ├── dataset_manager.py            # Dataset handling
│   └── model_registry.py             # Model definitions
│
├── tasks/                             # Task-specific validators
│   ├── base_task.py                  # Base task interface
│   ├── atlas_search_index_task.py    # Atlas Search index validation
│   ├── atlas_search_query_task.py    # Atlas Search query validation
│   └── mql_query_task.py             # MQL query validation
│
├── evaluation/                        # Model evaluation
│   ├── benchmark_runner.py           # Run benchmarks
│   ├── model_comparator.py           # Compare models
│   └── report_generator.py           # Generate reports
│
├── scripts/                           # User-facing scripts
│   ├── train_unified.py              # Main training script
│   ├── inference.py                  # Test inference
│   ├── compare_models.py             # Compare models
│   └── prepare_dataset.py            # Dataset preparation
│
├── ir_benchmarks/                     # IR benchmarks module (independent)
│   ├── README.md                     # IR benchmarks documentation
│   ├── relevance_metrics.py          # IR metrics (NDCG, MAP, MRR)
│   ├── benchmark_loader.py           # Load IR benchmarks
│   ├── atlas_search_executor.py      # Execute Atlas Search queries
│   └── ir_evaluation_pipeline.py     # End-to-end evaluation
│
├── config/                            # Configuration files
│   └── training_profiles.yaml        # Training profiles
│
├── training_data/                     # Training datasets
│   └── combined_training_data_10k.json
│
├── models/                            # Fine-tuned models (generated)
├── outputs/                           # Evaluation results (generated)
└── reports/                           # Training reports (generated)
```

---

## Troubleshooting

### Model Download Issues

**Problem**: Model fails to download

```bash
# Solution: Clear Hugging Face cache
rm -rf ~/.cache/huggingface/
python scripts/inference.py --model qwen2.5-coder-7b --prompt "Test"
```

### CUDA Out of Memory

**Problem**: OOM error during training

```bash
# Solution 1: Reduce batch size
python scripts/train_unified.py --batch-size 2

# Solution 2: Use smaller model
python scripts/train_unified.py --model qwen2.5-coder-7b  # Instead of 32b

# Solution 3: Enable gradient checkpointing (already enabled by default)
```

### Training Validation Failures

**Problem**: All validation results fail

```python
# Check your training data format
# Should match task-specific schema

# For Atlas Search Index task:
{
    "instruction": "Create an Atlas Search index...",
    "input": "Collection: users, Fields: name, email",
    "output": "{\"mappings\": {\"dynamic\": false, \"fields\": {...}}}"
}
```

### IR Benchmarks Connection Issues

**Problem**: Cannot connect to MongoDB Atlas

```bash
# Verify connection string
python -c "
from pymongo import MongoClient
client = MongoClient('your_connection_string')
client.admin.command('ping')
print('Connected successfully')
"
```

---

## Next Steps

1. **Start Simple**: Test inference with default model
2. **Quick Training**: Run quick_test profile
3. **Evaluate**: Check validation results
4. **Compare**: Compare different models
5. **Production**: Train with production profile
6. **IR Benchmarks**: Evaluate query quality (optional)

For more examples, see:
- `examples/` directory (coming soon)
- Individual module READMEs
- Test files: `tests/test_*.py`

---

## Support

- **Issues**: https://github.com/baf509/qwen-code-finetune/issues
- **Documentation**: See `docs/` directory
- **Examples**: See `examples/` directory
