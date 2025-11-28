# Qwen Model Fine-tuning with Unsloth

This project provides a complete setup for fine-tuning Qwen models using Unsloth, a fast and memory-efficient fine-tuning library. Supports multiple model sizes for comparison and evaluation.

## System Information

- **Python**: 3.10.12
- **GPU**: NVIDIA GeForce RTX 3090 (24GB VRAM)
- **CUDA**: 13.0
- **Method**: QLoRA (4-bit quantization with LoRA adapters)

## Supported Models

- **Qwen 2.5 Coder 7B** (`qwen2.5-coder-7b`) - Default, code-specialized, 7B parameters
- **Qwen3-8B** (`qwen3-8b`) - Newer generation base model, 8B parameters

See [MODEL_COMPARISON.md](MODEL_COMPARISON.md) for detailed comparison guide.

## Project Structure

```
qwen-code-finetune/
├── training_data/             # Training datasets (JSON files)
├── models/                    # Saved fine-tuned models
├── outputs/                   # Training outputs and checkpoints
├── scripts/
│   ├── finetune_qwen.py      # Main fine-tuning script (multi-model support)
│   ├── inference.py          # Inference and testing script
│   ├── compare_models.py     # Compare multiple models side-by-side
│   └── prepare_dataset.py    # Dataset preparation utilities
├── venv/                      # Python virtual environment
├── README.md                  # This file
├── MODEL_COMPARISON.md        # Multi-model comparison guide
└── QUICK_START.md             # Quick start guide
```

## Quick Start

### 1. Activate Virtual Environment

```bash
source venv/bin/activate
```

### 2. Prepare Your Dataset (Optional)

If you want to use a custom dataset:

```bash
cd scripts
python prepare_dataset.py
```

This creates a sample dataset. Modify `prepare_dataset.py` to load your own data.

### 3. Start Fine-tuning

Default model (Qwen 2.5 Coder 7B):
```bash
cd scripts
python finetune_qwen.py --data-file ../training_data/my_data.json
```

Or choose a specific model:
```bash
# Qwen 2.5 Coder 7B (default)
python finetune_qwen.py --model qwen2.5-coder-7b --data-file ../training_data/my_data.json

# Qwen3-8B
python finetune_qwen.py --model qwen3-8b --data-file ../training_data/my_data.json
```

The default configuration uses:
- **Model**: Qwen2.5-Coder-7B-Instruct
- **Dataset**: iamtarun/python_code_instructions_18k_alpaca (first 1000 examples)
- **Training steps**: 60 (for quick testing)
- **Batch size**: 2 per device
- **Gradient accumulation**: 4 steps

### 4. Test Your Model

After training, test the fine-tuned model:

```bash
python inference.py
```

This will:
1. Load your fine-tuned model
2. Run an example generation
3. Optionally start interactive mode

## Configuration

Edit the parameters in `finetune_qwen.py` to customize your training:

### Model Configuration
- `MODEL_NAME`: Which model to use (default: Qwen2.5-Coder-7B-Instruct)
- `MAX_SEQ_LENGTH`: Maximum sequence length (default: 2048)
- `LOAD_IN_4BIT`: Use 4-bit quantization (default: True)

### LoRA Configuration
- `LORA_R`: LoRA rank (default: 16)
- `LORA_ALPHA`: LoRA alpha scaling (default: 16)
- `TARGET_MODULES`: Which layers to apply LoRA

### Training Configuration
- `NUM_TRAIN_EPOCHS`: Number of epochs (default: 1)
- `PER_DEVICE_TRAIN_BATCH_SIZE`: Batch size (default: 2)
- `LEARNING_RATE`: Learning rate (default: 2e-4)
- `MAX_STEPS`: Maximum training steps (default: 60)

### Dataset Configuration
- `DATASET_NAME`: HuggingFace dataset to use
- `DATASET_SPLIT`: Which split and how much data

## Dataset Format

Your dataset should have these fields:
- `instruction`: The task or question
- `input`: Additional context (can be empty)
- `output`: The expected response

Example:
```json
{
  "instruction": "Write a Python function to reverse a string.",
  "input": "",
  "output": "def reverse_string(s):\n    return s[::-1]"
}
```

## Memory Usage

With the default configuration on RTX 3090:
- **4-bit model loading**: ~4-5GB VRAM
- **Training with QLoRA**: ~10-12GB VRAM
- **Peak usage**: ~14-16GB VRAM

You have 24GB available, so you can:
- Increase batch size
- Increase max sequence length
- Train with more LoRA parameters

## Saving and Loading Models

### Save LoRA Adapter (Small, ~100MB)
```python
model.save_pretrained("../models/qwen-code-lora")
```

### Save Full Merged Model (16-bit)
```python
model.save_pretrained_merged(
    "../models/qwen-code-merged-16bit",
    tokenizer,
    save_method="merged_16bit"
)
```

### Save for GGUF Export
```python
model.save_pretrained_gguf("../models/qwen-code-gguf", tokenizer)
```

## Advanced Features

### Using Your Own Dataset

1. Prepare your data in the correct format
2. Save as JSON or upload to HuggingFace Hub
3. Update `DATASET_NAME` in `finetune_qwen.py`
4. Modify `format_prompt()` function if needed

### Monitoring Training

The script logs:
- Loss values (should be 0.5-1.0 for healthy training)
- GPU memory usage
- Training speed (samples/second)
- Checkpoints saved every 25 steps

### Hyperparameter Tuning

For better results:
- **More data**: Use full dataset instead of 1000 examples
- **More steps**: Increase `MAX_STEPS` or use `NUM_TRAIN_EPOCHS`
- **Learning rate**: Try 1e-4 to 5e-4
- **LoRA rank**: Try 8, 16, 32, or 64

## Troubleshooting

### Out of Memory (OOM)
- Reduce `PER_DEVICE_TRAIN_BATCH_SIZE`
- Reduce `MAX_SEQ_LENGTH`
- Enable `packing=True` in SFTTrainer

### Training Too Slow
- Increase `PER_DEVICE_TRAIN_BATCH_SIZE`
- Reduce logging frequency
- Enable `packing=True`

### Loss Not Decreasing
- Check your dataset format
- Increase learning rate
- Train for more steps
- Ensure data quality

## Resources

- **Unsloth Documentation**: https://docs.unsloth.ai/
- **Qwen Models**: https://huggingface.co/Qwen
- **LoRA Paper**: https://arxiv.org/abs/2106.09685
- **Unsloth GitHub**: https://github.com/unslothai/unsloth

## Next Steps

1. Prepare your custom dataset
2. Adjust hyperparameters based on your use case
3. Train on full dataset
4. Evaluate on validation set
5. Export and deploy your model

## License

This project uses:
- Unsloth (Apache 2.0)
- Qwen models (check model card for license)
- Your training code is yours to use
