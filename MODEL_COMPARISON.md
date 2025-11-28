# Multi-Model Fine-tuning and Comparison Guide

This guide explains how to fine-tune multiple Qwen models and compare their performance.

## Available Models

The project currently supports:

1. **Qwen 2.5 Coder 7B** (`qwen2.5-coder-7b`)
   - HuggingFace: `Qwen/Qwen2.5-Coder-7B-Instruct`
   - Specialized for code generation
   - 7 billion parameters
   - Default model
   - Faster training and inference

2. **Qwen3-8B** (`qwen3-8b`)
   - HuggingFace: `Qwen/Qwen3-8B`
   - Newer generation base model
   - 8 billion parameters
   - General purpose model (not code-specialized)
   - Good for versatile tasks beyond just coding

## Fine-tuning Different Models

### Basic Usage

Train with Qwen 2.5 Coder 7B (default):
```bash
cd scripts
source ../venv/bin/activate
python finetune_qwen.py --data-file ../training_data/my_data.json
```

Train with Qwen3-8B:
```bash
python finetune_qwen.py \
  --model qwen3-8b \
  --data-file ../training_data/my_data.json
```

### Model Output Directories

By default, models are saved with auto-generated names:
- Qwen 2.5 Coder 7B → `../models/qwen2.5-coder-7b-lora/`
- Qwen3-8B → `../models/qwen3-8b-lora/`

Custom output name:
```bash
python finetune_qwen.py \
  --model qwen3-8b \
  --data-file ../training_data/my_data.json \
  --output-name my-custom-model
```

This saves to `../models/my-custom-model/`

### Training Both Models

Train both models on the same dataset:

```bash
# Train Qwen 2.5 Coder 7B
python finetune_qwen.py \
  --model qwen2.5-coder-7b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500 \
  --batch-size 4

# Train Qwen3-8B
python finetune_qwen.py \
  --model qwen3-8b \
  --data-file ../training_data/combined_training_data_10k.json \
  --max-steps 500 \
  --batch-size 4
```

## Testing Individual Models

### Using inference.py

Test a specific model:
```bash
# Test Qwen 2.5 Coder 7B
python inference.py --model-path ../models/qwen2.5-coder-7b-lora

# Test Qwen3-8B
python inference.py --model-path ../models/qwen3-8b-lora
```

Single prompt test:
```bash
python inference.py \
  --model-path ../models/qwen3-8b-lora \
  --prompt "Create a search index for the 'products' collection"
```

## Comparing Models Side-by-Side

### Using compare_models.py

Compare two or more models on the same prompts:

```bash
python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts "Create a basic search index" "How do I index numeric fields?"
```

### Load Prompts from File

Create a prompts file (`../test_prompts.json`):
```json
[
  "Create a search index on the 'products' collection for the 'name' field with default settings.",
  "How do I create an Atlas Search index for a numeric field called 'price'?",
  "Explain how to create a compound index mapping for both string and numeric fields."
]
```

Run comparison:
```bash
python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts-file ../test_prompts.json
```

### Save Comparison Results

Save outputs to JSON for later analysis:
```bash
python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts-file ../test_prompts.json \
  --output ../comparison_results.json
```

The output file will contain:
```json
{
  "timestamp": "2025-01-26T10:30:00",
  "models": ["../models/qwen2.5-coder-7b-lora", "../models/qwen3-8b-lora"],
  "comparisons": [
    {
      "prompt": "...",
      "responses": {
        "qwen2.5-coder-7b-lora": "...",
        "qwen3-8b-lora": "..."
      }
    }
  ]
}
```

## Performance Considerations

### Memory Usage

Both models use ~6-8GB VRAM with 4-bit quantization:
- Qwen 2.5 Coder 7B: ~6.5GB
- Qwen3-8B: ~7-8GB

Your RTX 3090 (24GB) can comfortably handle either model.

### Training Time

Approximate training times (500 steps, batch size 4, 10k examples):
- Qwen 2.5 Coder 7B: ~55-60 minutes
- Qwen3-8B: ~60-70 minutes

### Inference Speed

Both models have similar inference speeds with Unsloth optimization:
- ~3-5 tokens/second at temperature 0.7
- 2x faster with `FastLanguageModel.for_inference()`

## Evaluation Strategies

### Quantitative Comparison

1. **Training Loss**: Compare final loss values during training
2. **Response Length**: Measure average response length
3. **Code Validity**: Test if generated code executes without errors
4. **JSON Validity**: For Atlas Search indexes, validate JSON structure

### Qualitative Comparison

1. **Accuracy**: Does it provide correct index definitions?
2. **Completeness**: Does it include all necessary fields?
3. **Explanation Quality**: How well does it explain the reasoning?
4. **Code Style**: Is the generated code well-formatted?

### Example Evaluation Workflow

```bash
# 1. Train both models
python finetune_qwen.py --model qwen2.5-coder-7b --data-file ../training_data/combined_training_data_10k.json --max-steps 500
python finetune_qwen.py --model qwen3-8b --data-file ../training_data/combined_training_data_10k.json --max-steps 500

# 2. Create test prompts
echo '[
  "Create a search index for fuzzy text matching",
  "How do I index dates for range queries?",
  "Create a compound index for multiple field types"
]' > ../test_prompts.json

# 3. Run comparison
python compare_models.py \
  --models ../models/qwen2.5-coder-7b-lora ../models/qwen3-8b-lora \
  --prompts-file ../test_prompts.json \
  --output ../results.json

# 4. Review results
cat ../results.json | python -m json.tool
```

## Tips for Model Selection

### Choose Qwen 2.5 Coder 7B when:
- You want faster training (slightly)
- Memory is limited
- Your task is straightforward code generation
- You prefer the established model

### Choose Qwen3-8B when:
- You want to try the newer Qwen3 generation
- Your task is general-purpose (not just coding)
- You want to compare against the code-specialized model
- You're willing to fine-tune a base model for your specific use case

### Train Both When:
- You're unsure which performs better
- You want to A/B test on real use cases
- You need to serve different model sizes
- You're researching model performance differences

## Advanced: Ensemble Approaches

You can also use both models together:

1. **Majority Vote**: Run the same prompt through both, pick the more common answer
2. **Best of N**: Generate multiple responses, pick the best
3. **Specialized Routing**: Use 7B for simple queries, 8B for complex ones

## Troubleshooting

### Model Not Found
```bash
# List available models
ls -la ../models/
```

### Out of Memory
If you run out of VRAM:
```bash
# Reduce batch size
python finetune_qwen.py --model qwen3-8b --data-file ... --batch-size 2

# Or use gradient accumulation to maintain effective batch size
# (already configured by default: 4 accumulation steps)
```

### Comparison Takes Too Long
```bash
# Reduce max tokens
python compare_models.py --models ... --max-tokens 256

# Or test on fewer prompts first
python compare_models.py --models ... --prompts "Single test prompt"
```

## Next Steps

1. Train both models on your dataset
2. Run comparison on representative test prompts
3. Evaluate which performs better for your use case
4. Deploy the better-performing model
5. Iterate with more training data based on weaknesses found

See the main README.md for additional documentation.
