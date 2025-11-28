# Qwen Fine-Tuning Framework

Modular framework for fine-tuning Qwen models with task-specific validation and IR benchmark evaluation.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## Features

### Module 1: Model Fine-Tuning
- 🎯 **Task-specific validation**: Validate generated outputs match expected formats
- 🔧 **Modular architecture**: Easy to extend with new models and tasks
- 📊 **Comprehensive evaluation**: Automated model comparison and reporting
- ⚡ **Multiple model support**: Qwen2.5-Coder and Qwen3 variants (7B, 14B, 32B)
- 🎛️ **Training profiles**: Quick test, development, and production configurations

### Module 2: IR Benchmarks (Independent)
- 📈 **Standard IR metrics**: NDCG, MAP, MRR, Precision@K, Recall@K
- 🎯 **6 major benchmarks**: MSLR-WEB30K/10K, MQ2007/2008, LETOR, Robust04
- 🔍 **MongoDB Atlas integration**: Real Atlas Search query evaluation
- 🤖 **Auto-loading**: Automatically load benchmark data to MongoDB
- 🏆 **Multi-strategy comparison**: Compare different query generation approaches

---

## Quick Start

### Installation

\`\`\`bash
git clone https://github.com/baf509/qwen-code-finetune.git
cd qwen-code-finetune
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
\`\`\`

### Basic Usage

#### 1. Test Inference

\`\`\`bash
python scripts/inference.py \
    --model qwen2.5-coder-7b \
    --prompt "Create an Atlas Search index for text search"
\`\`\`

#### 2. Fine-Tune a Model

\`\`\`bash
python scripts/train_unified.py \
    --task atlas_search_index \
    --model qwen2.5-coder-7b \
    --dataset combined_training_data_10k.json \
    --profile quick_test
\`\`\`

#### 3. Compare Models

\`\`\`bash
python scripts/compare_models.py \
    --model1 models/qwen2.5-coder-7b_atlas_search_index_final \
    --model2 models/qwen2.5-coder-14b_atlas_search_index_final \
    --test-data training_data/test_set.json
\`\`\`

---

## Documentation

- **[GETTING_STARTED.md](GETTING_STARTED.md)** - Complete guide with all examples
- **[docs/development/](docs/development/)** - Development history and architecture
- **[docs/ir_benchmarks/](docs/ir_benchmarks/)** - IR benchmarks module documentation

---

## Supported Models

| Model | Size | Status |
|-------|------|--------|
| qwen2.5-coder-7b | 7B | ✅ Default |
| qwen2.5-coder-14b | 14B | ✅ Available |
| qwen2.5-coder-32b | 32B | ✅ Available |
| qwen2.5-7b | 7B | ✅ Available |
| qwen2.5-14b | 14B | ✅ Available |
| qwen2.5-32b | 32B | ✅ Available |
| qwen3-8b | 8B | ✅ Tested |

Models auto-download on first use. See [GETTING_STARTED.md](GETTING_STARTED.md#downloading-models) for details.

---

## Project Structure

\`\`\`
qwen-code-finetune/
├── README.md                    # This file
├── GETTING_STARTED.md           # Complete usage guide
│
├── core/                        # Fine-tuning framework
├── tasks/                       # Task validators
├── evaluation/                  # Model comparison
├── scripts/                     # CLI tools
├── ir_benchmarks/               # IR evaluation (independent)
│
├── docs/                        # Documentation
│   ├── development/            # Development history
│   └── ir_benchmarks/          # IR benchmarks docs
│
├── examples/                    # Example scripts
├── tests/                       # Test suite
├── config/                      # Configuration files
├── training_data/               # Datasets
├── models/                      # Fine-tuned models (generated)
├── outputs/                     # Results (generated)
└── reports/                     # Reports (generated)
\`\`\`

See [GETTING_STARTED.md](GETTING_STARTED.md#project-structure) for detailed structure.

---

## Examples

All examples available in [GETTING_STARTED.md](GETTING_STARTED.md#examples):

- Download and test Qwen2.5-Coder-32B
- Train with custom configuration
- Test fine-tuned models
- Compare different model sizes
- Run IR benchmark evaluation
- Compare query generation strategies

---

## Contributing

Contributions welcome! See `docs/development/` for architecture details.

---

## License

MIT License - see LICENSE file

---

## Support

- **Complete Guide**: [GETTING_STARTED.md](GETTING_STARTED.md)
- **Issues**: https://github.com/baf509/qwen-code-finetune/issues
- **Examples**: `examples/` directory
