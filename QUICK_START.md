# Quick Start Guide

## Available Models

This project supports multiple Qwen models:
- **Qwen 2.5 Coder 7B** (`qwen2.5-coder-7b`) - Default, code-specialized, 7B parameters
- **Qwen3-8B** (`qwen3-8b`) - Newer generation base model, 8B parameters

See [MODEL_COMPARISON.md](MODEL_COMPARISON.md) for detailed comparison.

## Using Your Own Training Data

### Step 1: Prepare Your Data

You have two format options:

#### Option A: Question-Answer Format (Simpler)
Create a JSON file in `training_data/` folder:

```json
[
  {
    "question": "Write a Python function to reverse a string.",
    "response": "Here's the solution:\n\n```python\ndef reverse_string(s):\n    return s[::-1]\n```"
  },
  {
    "question": "How do I check if a number is even?",
    "response": "You can use the modulo operator:\n\n```python\ndef is_even(n):\n    return n % 2 == 0\n```"
  }
]
```

#### Option B: Instruction Format (More Flexible)
```json
[
  {
    "instruction": "Fix this code",
    "input": "def add(a, b)\n    return a + b",
    "output": "The code is missing a colon:\n\n```python\ndef add(a, b):\n    return a + b\n```"
  },
  {
    "instruction": "Write a function to check if a number is prime",
    "input": "",
    "output": "Here's a function:\n\n```python\ndef is_prime(n):..."
  }
]
```

Save your file as `training_data/my_data.json`

### Step 2: Run Fine-tuning

```bash
# Activate virtual environment
source venv/bin/activate

# Navigate to scripts folder
cd scripts

# Train with default model (Qwen 2.5 Coder 7B)
python finetune_qwen.py --data-file ../training_data/my_data.json

# Or train with Qwen3-8B
python finetune_qwen.py --model qwen3-8b --data-file ../training_data/my_data.json
```

### Step 3: Test Your Model

```bash
# Test default model
python inference.py --model-path ../models/qwen2.5-coder-7b-lora

# Test Qwen3-8B
python inference.py --model-path ../models/qwen3-8b-lora

# Compare both models
python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts "Your test prompt here"
```

## Command Line Options

### Basic Usage
```bash
# Use local JSON file with default model
python finetune_qwen.py --data-file ../training_data/my_data.json

# Choose specific model
python finetune_qwen.py --model qwen3-8b --data-file ../training_data/my_data.json

# Use HuggingFace dataset
python finetune_qwen.py --dataset "iamtarun/python_code_instructions_18k_alpaca"

# Use subset of HuggingFace dataset
python finetune_qwen.py --dataset "some/dataset" --split "train[:500]"
```

### Advanced Options
```bash
# Customize training parameters
python finetune_qwen.py \
  --data-file ../training_data/my_data.json \
  --max-steps 100 \
  --batch-size 4 \
  --learning-rate 3e-4
```

Available parameters:
- `--model`: Model to fine-tune (`qwen2.5-coder-7b` or `qwen3-8b`)
- `--data-file`: Path to local JSON training data
- `--dataset`: HuggingFace dataset name
- `--split`: Dataset split (e.g., `train[:1000]`)
- `--max-steps`: Maximum training steps
- `--batch-size`: Batch size per GPU
- `--learning-rate`: Learning rate
- `--output-name`: Custom name for output model directory

## Example Training Sessions

### Quick Test (5-10 minutes)
```bash
# Use example data with minimal training
python finetune_qwen.py \
  --data-file ../training_data/example_qa_pairs.json \
  --max-steps 20
```

### Small Dataset Training (30-60 minutes)
```bash
# 100-500 examples
python finetune_qwen.py \
  --data-file ../training_data/my_data.json \
  --max-steps 200
```

### Full Dataset Training (2-4 hours)
```bash
# Remove max-steps to train on full dataset
python finetune_qwen.py \
  --data-file ../training_data/my_data.json
```

## Tips for Success

### Data Quality
1. **Start small**: 50-100 examples for initial testing
2. **Quality over quantity**: Better to have 100 good examples than 1000 poor ones
3. **Diverse examples**: Cover different aspects of your use case
4. **Consistent format**: Use the same JSON structure throughout

### Training Strategy
1. **Test first**: Run 20-60 steps to verify everything works
2. **Monitor loss**: Should decrease gradually (0.5-1.0 is good)
3. **Iterate**: Train → Test → Add more data → Repeat
4. **Save checkpoints**: Models are saved every 25 steps by default

### Format Choice
- **Use Q&A format** for: Simple questions, conversational data
- **Use Instruction format** for: Code review, multi-step tasks, context-heavy tasks

## Troubleshooting

### "FileNotFoundError: Data file not found"
Make sure your path is correct. Use relative path from `scripts/` folder:
```bash
--data-file ../training_data/my_data.json  # Correct
--data-file training_data/my_data.json     # Wrong (missing ../)
```

### "Unknown dataset format"
Your JSON must have either:
- `question` and `response` fields, OR
- `instruction` and `output` fields

Check example files in `training_data/` folder.

### "Out of memory"
Reduce batch size:
```bash
python finetune_qwen.py --data-file ... --batch-size 1
```

## Next Steps

After training:
1. Test with `inference.py`
2. Try your model on real tasks
3. Identify gaps and add more training data
4. Re-train and improve

See the main README.md for more detailed documentation.
