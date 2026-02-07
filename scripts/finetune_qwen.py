#!/usr/bin/env python3
"""
Fine-tuning Qwen Code 2.5 7B with Unsloth
This script demonstrates how to fine-tune a code model using QLoRA (4-bit quantization)
"""

import torch
import argparse
import os
from unsloth import FastLanguageModel
from datasets import load_dataset, Dataset
from trl import SFTTrainer
from transformers import TrainingArguments

# ============================================================================
# Configuration Parameters
# ============================================================================

# Model Configuration
AVAILABLE_MODELS = {
    "qwen2.5-coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct",
    "qwen3-8b": "Qwen/Qwen3-8B",  # Qwen 3 8B base model
}
DEFAULT_MODEL = "qwen2.5-coder-7b"
MODEL_NAME = AVAILABLE_MODELS[DEFAULT_MODEL]  # Default model
MAX_SEQ_LENGTH = 2048  # Maximum sequence length (context window)
DTYPE = None  # Auto-detect dtype (Float16 for Tesla T4, V100, Bfloat16 for Ampere+)
LOAD_IN_4BIT = True  # Use 4bit quantization to reduce memory usage

# LoRA Configuration
LORA_R = 16  # LoRA attention dimension
LORA_ALPHA = 16  # LoRA scaling factor
LORA_DROPOUT = 0  # LoRA dropout (0 is optimized)
TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj",
                  "gate_proj", "up_proj", "down_proj"]  # Modules to apply LoRA

# Training Configuration
OUTPUT_DIR = "../outputs"  # Where to save the model
NUM_TRAIN_EPOCHS = 1  # Number of training epochs
PER_DEVICE_TRAIN_BATCH_SIZE = 2  # Batch size per GPU
GRADIENT_ACCUMULATION_STEPS = 4  # Gradient accumulation steps
LEARNING_RATE = 2e-4  # Learning rate
MAX_STEPS = 60  # Max training steps (set to -1 for full epochs)
WARMUP_STEPS = 5  # Number of warmup steps
LOGGING_STEPS = 1  # Log every N steps
SAVE_STEPS = 25  # Save checkpoint every N steps

# Dataset Configuration
DATASET_NAME = "iamtarun/python_code_instructions_18k_alpaca"  # Example dataset
DATASET_SPLIT = "train[:1000]"  # Use first 1000 examples for quick testing
LOCAL_DATA_FILE = None  # Set to path of local JSON file, or use --data-file argument


# ============================================================================
# Main Fine-tuning Script
# ============================================================================

def detect_dataset_format(dataset):
    """
    Auto-detect the dataset format by checking column names.
    Returns: 'qa' for question/response, 'instruction' for instruction/input/output
    """
    # For streaming datasets, take the first example to check format
    if hasattr(dataset, 'column_names') and dataset.column_names is not None:
        columns = dataset.column_names
    else:
        # For streaming, peek at first example
        first_example_iter = iter(dataset.take(1))
        first_example = next(first_example_iter)
        columns = list(first_example.keys())

    if 'question' in columns and 'response' in columns:
        return 'qa'
    elif 'instruction' in columns and 'output' in columns:
        return 'instruction'
    else:
        raise ValueError(
            f"Unknown dataset format. Columns found: {columns}\n"
            "Expected either 'question'/'response' or 'instruction'/'input'/'output'"
        )


def format_prompt_qa(examples):
    """
    Format Q&A dataset into chat format.
    Expects: question, response
    """
    texts = []
    for question, response in zip(
        examples.get("question", []),
        examples.get("response", [])
    ):
        text = f"""<|im_start|>system
You are a helpful coding assistant.<|im_end|>
<|im_start|>user
{question}<|im_end|>
<|im_start|>assistant
{response}<|im_end|>"""
        texts.append(text)
    return {"text": texts}


def format_prompt_instruction(examples):
    """
    Format instruction dataset into chat format.
    Expects: instruction, input (optional), output
    """
    texts = []
    for instruction, input_text, output in zip(
        examples.get("instruction", [""]*len(examples.get("output", []))),
        examples.get("input", [""]*len(examples.get("output", []))),
        examples.get("output", [""])
    ):
        # Qwen2.5 uses a specific chat template
        # You can customize this based on your needs
        if input_text:
            text = f"""<|im_start|>system
You are a helpful coding assistant.<|im_end|>
<|im_start|>user
{instruction}

{input_text}<|im_end|>
<|im_start|>assistant
{output}<|im_end|>"""
        else:
            text = f"""<|im_start|>system
You are a helpful coding assistant.<|im_end|>
<|im_start|>user
{instruction}<|im_end|>
<|im_start|>assistant
{output}<|im_end|>"""
        texts.append(text)
    return {"text": texts}


def load_local_dataset(file_path, streaming=False):
    """Load dataset from local JSON file

    Args:
        file_path: Path to JSON file
        streaming: If True, load dataset in streaming mode (memory efficient for large files)
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found: {file_path}")

    print(f"Loading dataset from local file: {file_path}")
    if streaming:
        print("Using streaming mode (memory efficient for large datasets)")
        dataset = load_dataset('json', data_files=file_path, split='train', streaming=True)
    else:
        dataset = load_dataset('json', data_files=file_path, split='train')
    return dataset


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Fine-tune Qwen models with Unsloth"
    )
    parser.add_argument(
        '--model',
        type=str,
        choices=list(AVAILABLE_MODELS.keys()),
        default=DEFAULT_MODEL,
        help=f'Model to fine-tune. Options: {", ".join(AVAILABLE_MODELS.keys())} (default: {DEFAULT_MODEL})'
    )
    parser.add_argument(
        '--data-file',
        type=str,
        default=None,
        help='Path to local JSON training data file (e.g., ../training_data/example_qa_pairs.json)'
    )
    parser.add_argument(
        '--dataset',
        type=str,
        default=None,
        help='HuggingFace dataset name (e.g., iamtarun/python_code_instructions_18k_alpaca)'
    )
    parser.add_argument(
        '--split',
        type=str,
        default=None,
        help='Dataset split (e.g., train[:1000])'
    )
    parser.add_argument(
        '--max-steps',
        type=int,
        default=None,
        help='Maximum training steps (overrides MAX_STEPS)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=None,
        help='Batch size per device (overrides PER_DEVICE_TRAIN_BATCH_SIZE)'
    )
    parser.add_argument(
        '--learning-rate',
        type=float,
        default=None,
        help='Learning rate (overrides LEARNING_RATE)'
    )
    parser.add_argument(
        '--output-name',
        type=str,
        default=None,
        help='Custom name for output model directory (default: auto-generated based on model name)'
    )
    parser.add_argument(
        '--streaming',
        action='store_true',
        help='Use streaming mode for large datasets (memory efficient, loads data on-the-fly)'
    )
    return parser.parse_args()


def main():
    # Parse command line arguments
    args = parse_args()

    # Override config with command line arguments
    model_key = args.model
    model_name = AVAILABLE_MODELS[model_key]
    max_steps = args.max_steps if args.max_steps is not None else MAX_STEPS
    batch_size = args.batch_size if args.batch_size is not None else PER_DEVICE_TRAIN_BATCH_SIZE
    learning_rate = args.learning_rate if args.learning_rate is not None else LEARNING_RATE

    # Generate output directory name
    if args.output_name:
        output_model_dir = f"../models/{args.output_name}"
    else:
        output_model_dir = f"../models/{model_key}-lora"

    print("=" * 80)
    print(f"Starting {model_key.upper()} Fine-tuning with Unsloth")
    print("=" * 80)

    # ========================================================================
    # Step 1: Load the Model with 4-bit Quantization
    # ========================================================================
    print("\n[1/5] Loading model...")
    print(f"Model: {model_name}")
    print(f"Max sequence length: {MAX_SEQ_LENGTH}")
    print(f"4-bit quantization: {LOAD_IN_4BIT}")

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_name,
        max_seq_length=MAX_SEQ_LENGTH,
        dtype=DTYPE,
        load_in_4bit=LOAD_IN_4BIT,
        # token="hf_...",  # Uncomment and add your HuggingFace token if needed
    )

    print("Model loaded successfully!")

    # ========================================================================
    # Step 2: Add LoRA Adapters
    # ========================================================================
    print("\n[2/5] Adding LoRA adapters...")
    print(f"LoRA r: {LORA_R}, alpha: {LORA_ALPHA}, dropout: {LORA_DROPOUT}")

    model = FastLanguageModel.get_peft_model(
        model,
        r=LORA_R,
        target_modules=TARGET_MODULES,
        lora_alpha=LORA_ALPHA,
        lora_dropout=LORA_DROPOUT,
        bias="none",
        use_gradient_checkpointing="unsloth",  # Unsloth's optimized checkpointing
        random_state=3407,
        use_rslora=False,
        loftq_config=None,
    )

    print("LoRA adapters added successfully!")

    # ========================================================================
    # Step 3: Load and Prepare Dataset
    # ========================================================================
    print("\n[3/5] Loading dataset...")

    # Determine data source
    if args.data_file:
        # Load from local JSON file
        dataset = load_local_dataset(args.data_file, streaming=args.streaming)
        print(f"Loaded from file: {args.data_file}")
    elif LOCAL_DATA_FILE:
        # Use configured local file
        dataset = load_local_dataset(LOCAL_DATA_FILE, streaming=args.streaming)
        print(f"Loaded from file: {LOCAL_DATA_FILE}")
    else:
        # Load from HuggingFace
        dataset_name = args.dataset if args.dataset else DATASET_NAME
        dataset_split = args.split if args.split else DATASET_SPLIT
        print(f"Dataset: {dataset_name}")
        print(f"Split: {dataset_split}")
        dataset = load_dataset(dataset_name, split=dataset_split, streaming=args.streaming)

    if args.streaming:
        print(f"Dataset: Streaming mode (size unknown until iteration)")
    else:
        print(f"Dataset size: {len(dataset)} examples")

    # Auto-detect format and choose formatter
    dataset_format = detect_dataset_format(dataset)
    print(f"Detected dataset format: {dataset_format}")

    if dataset_format == 'qa':
        format_function = format_prompt_qa
        print("Using Q&A format (question/response)")
    else:
        format_function = format_prompt_instruction
        print("Using instruction format (instruction/input/output)")

    # Format the dataset
    print("Formatting dataset...")
    if hasattr(dataset, 'column_names') and dataset.column_names is not None:
        remove_cols = list(dataset.column_names)
    else:
        # For streaming, get columns from first example
        first_ex_iter = iter(dataset.take(1))
        first_ex = next(first_ex_iter)
        remove_cols = list(first_ex.keys())

    dataset = dataset.map(
        format_function,
        batched=True,
        remove_columns=remove_cols
    )

    print("Dataset prepared successfully!")
    if not args.streaming:
        print(f"Sample formatted text:\n{dataset[0]['text'][:500]}...\n")
    else:
        # For streaming, peek at first example
        first_formatted = next(iter(dataset.take(1)))
        print(f"Sample formatted text:\n{first_formatted['text'][:500]}...\n")

    # ========================================================================
    # Step 4: Configure Training
    # ========================================================================
    print("\n[4/5] Configuring training...")

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=MAX_SEQ_LENGTH,
        dataset_num_proc=2,
        packing=False,  # Can make training 5x faster for short sequences
        args=TrainingArguments(
            per_device_train_batch_size=batch_size,
            gradient_accumulation_steps=GRADIENT_ACCUMULATION_STEPS,
            warmup_steps=WARMUP_STEPS,
            max_steps=max_steps,
            # num_train_epochs=NUM_TRAIN_EPOCHS,  # Uncomment to use epochs instead
            learning_rate=learning_rate,
            fp16=not torch.cuda.is_bf16_supported(),
            bf16=torch.cuda.is_bf16_supported(),
            logging_steps=LOGGING_STEPS,
            optim="adamw_8bit",
            weight_decay=0.01,
            lr_scheduler_type="linear",
            seed=3407,
            output_dir=OUTPUT_DIR,
            save_steps=SAVE_STEPS,
            save_total_limit=2,
        ),
    )

    print("Training configured successfully!")

    # ========================================================================
    # Step 5: Start Training
    # ========================================================================
    print("\n[5/5] Starting training...")
    print("=" * 80)

    # Show GPU stats before training
    gpu_stats = torch.cuda.get_device_properties(0)
    start_gpu_memory = round(torch.cuda.max_memory_reserved() / 1024 / 1024 / 1024, 3)
    max_memory = round(gpu_stats.total_memory / 1024 / 1024 / 1024, 3)
    print(f"GPU: {gpu_stats.name}")
    print(f"Max memory: {max_memory} GB")
    print(f"Memory reserved before training: {start_gpu_memory} GB")
    print("=" * 80)

    # Train the model
    trainer_stats = trainer.train()

    # Show GPU stats after training
    used_memory = round(torch.cuda.max_memory_reserved() / 1024 / 1024 / 1024, 3)
    used_memory_for_lora = round(used_memory - start_gpu_memory, 3)
    used_percentage = round(used_memory / max_memory * 100, 3)
    lora_percentage = round(used_memory_for_lora / max_memory * 100, 3)

    print("\n" + "=" * 80)
    print("Training completed!")
    print("=" * 80)
    print(f"Peak reserved memory: {used_memory} GB ({used_percentage}%)")
    print(f"Peak reserved memory for training: {used_memory_for_lora} GB ({lora_percentage}%)")
    print(f"Training time: {trainer_stats.metrics['train_runtime']:.2f} seconds")
    print(f"Training samples/second: {trainer_stats.metrics['train_samples_per_second']:.2f}")

    # ========================================================================
    # Step 6: Save the Model
    # ========================================================================
    print("\n" + "=" * 80)
    print("Saving model...")
    print("=" * 80)

    # Save the LoRA model (much smaller than full model)
    model.save_pretrained(output_model_dir)
    tokenizer.save_pretrained(output_model_dir)
    print(f"Model saved to: {output_model_dir}")

    # Optionally save to 16-bit for GGUF or full precision
    # model.save_pretrained_merged("../models/qwen-code-merged-16bit", tokenizer, save_method="merged_16bit")
    # model.push_to_hub_merged("username/model", tokenizer, save_method="merged_16bit")

    print("\n" + "=" * 80)
    print("Fine-tuning complete!")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Test your model with inference.py")
    print("2. Evaluate on your validation set")
    print("3. Export to GGUF for llama.cpp if needed")
    print("=" * 80)


if __name__ == "__main__":
    main()
