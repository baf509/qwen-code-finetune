#!/usr/bin/env python3
"""
Unified training script using the new modular architecture.

This demonstrates how to use the new ConfigLoader, ModelRegistry,
and DatasetManager to train models with any task.
"""

import os
import sys
import argparse
import torch
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core import ConfigLoader, ModelRegistry, DatasetManager
from transformers import TrainingArguments
from trl import SFTTrainer


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Train models using the unified modular architecture"
    )

    # Required arguments
    parser.add_argument(
        '--task',
        type=str,
        required=True,
        help='Task name (e.g., atlas_search_index, atlas_search_query, mql_query)'
    )
    parser.add_argument(
        '--model',
        type=str,
        required=True,
        help='Model name from config/models.yaml (e.g., qwen2.5-coder-7b)'
    )
    parser.add_argument(
        '--dataset',
        type=str,
        required=True,
        help='Dataset filename (e.g., combined_training_data_10k.json)'
    )

    # Optional arguments
    parser.add_argument(
        '--profile',
        type=str,
        default='standard',
        help='Training profile from config/training_profiles.yaml (default: standard)'
    )
    parser.add_argument(
        '--output-name',
        type=str,
        default=None,
        help='Custom name for output model directory (default: auto-generated)'
    )
    parser.add_argument(
        '--experiment',
        type=str,
        default=None,
        help='Experiment name for tracking (default: auto-generated)'
    )

    # Override options
    parser.add_argument(
        '--max-steps',
        type=int,
        default=None,
        help='Override max training steps'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=None,
        help='Override batch size'
    )
    parser.add_argument(
        '--learning-rate',
        type=float,
        default=None,
        help='Override learning rate'
    )

    return parser.parse_args()


def main():
    """Main training function."""
    args = parse_args()

    print("=" * 80)
    print("Unified Model Training with Modular Architecture")
    print("=" * 80)

    # ========================================================================
    # Step 1: Initialize Configuration
    # ========================================================================
    print("\n[1/6] Loading configuration...")

    # Get the project root directory (parent of scripts/)
    project_root = Path(__file__).parent.parent
    config_dir = project_root / "config"

    config_loader = ConfigLoader(str(config_dir))

    # Validate task
    if not config_loader.validate_task(args.task):
        print(f"Error: Task '{args.task}' not found in config/tasks.yaml")
        tasks = config_loader.load_tasks()['tasks'].keys()
        print(f"Available tasks: {', '.join(tasks)}")
        sys.exit(1)

    # Validate model
    if not config_loader.validate_model(args.model):
        print(f"Error: Model '{args.model}' not found in config/models.yaml")
        models = config_loader.load_models()['models'].keys()
        print(f"Available models: {', '.join(models)}")
        sys.exit(1)

    # Validate profile
    if not config_loader.validate_profile(args.profile):
        print(f"Error: Profile '{args.profile}' not found in config/training_profiles.yaml")
        profiles = config_loader.load_training_profiles()['profiles'].keys()
        print(f"Available profiles: {', '.join(profiles)}")
        sys.exit(1)

    print(f"✓ Task: {args.task}")
    print(f"✓ Model: {args.model}")
    print(f"✓ Dataset: {args.dataset}")
    print(f"✓ Profile: {args.profile}")

    # ========================================================================
    # Step 2: Initialize Model Registry and Load Model
    # ========================================================================
    print("\n[2/6] Loading model...")

    model_registry = ModelRegistry(config_loader)
    model, tokenizer = model_registry.load_model(args.model)

    # Apply LoRA
    model = model_registry.apply_lora(model)

    # ========================================================================
    # Step 3: Load and Prepare Dataset
    # ========================================================================
    print("\n[3/6] Loading dataset...")

    datasets_root = project_root / "training_data"
    dataset_manager = DatasetManager(config_loader, str(datasets_root))
    dataset = dataset_manager.load_dataset(args.task, args.dataset)

    # Validate dataset
    print("\nValidating dataset...")
    validation = dataset_manager.validate_dataset(dataset, args.task)

    if not validation['valid']:
        print("Dataset validation failed:")
        for error in validation['errors']:
            print(f"  ERROR: {error}")
        sys.exit(1)

    if validation['warnings']:
        print("Dataset warnings:")
        for warning in validation['warnings']:
            print(f"  WARNING: {warning}")

    print(f"✓ Dataset format: {validation['format']}")
    print(f"✓ Dataset size: {validation['size']} examples")

    # Format dataset for training
    dataset = dataset_manager.format_for_training(dataset, args.task)

    # ========================================================================
    # Step 4: Configure Training
    # ========================================================================
    print("\n[4/6] Configuring training...")

    # Load training profile
    profiles_config = config_loader.load_training_profiles()
    profile = profiles_config['profiles'][args.profile]
    training_config = profiles_config['training']

    # Apply overrides
    max_steps = args.max_steps if args.max_steps is not None else profile['max_steps']
    batch_size = args.batch_size if args.batch_size is not None else profile['batch_size']
    learning_rate = args.learning_rate if args.learning_rate is not None else profile['learning_rate']

    # Generate output directory
    if args.output_name:
        output_model_dir = f"models/{args.task}/{args.output_name}"
    else:
        output_model_dir = f"models/{args.task}/{args.model}-lora"

    print(f"Profile: {args.profile} - {profile['description']}")
    print(f"Max steps: {max_steps}")
    print(f"Batch size: {batch_size}")
    print(f"Learning rate: {learning_rate}")
    print(f"Output: {output_model_dir}")

    # ========================================================================
    # Step 5: Train Model
    # ========================================================================
    print("\n[5/6] Starting training...")
    print("=" * 80)

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=training_config['max_seq_length'],
        dataset_num_proc=2,
        packing=training_config['packing'],
        args=TrainingArguments(
            per_device_train_batch_size=batch_size,
            gradient_accumulation_steps=profile['gradient_accumulation_steps'],
            warmup_steps=profile['warmup_steps'],
            max_steps=max_steps,
            learning_rate=learning_rate,
            fp16=not torch.cuda.is_bf16_supported(),
            bf16=torch.cuda.is_bf16_supported(),
            logging_steps=profile['logging_steps'],
            optim=training_config['optim'],
            weight_decay=training_config['weight_decay'],
            lr_scheduler_type=training_config['lr_scheduler_type'],
            seed=training_config['seed'],
            output_dir=training_config['output_dir'],
            save_steps=profile['save_steps'],
            save_total_limit=training_config['save_total_limit'],
        ),
    )

    # Show GPU stats
    if torch.cuda.is_available():
        gpu_stats = torch.cuda.get_device_properties(0)
        start_memory = round(torch.cuda.max_memory_reserved() / 1024 / 1024 / 1024, 3)
        max_memory = round(gpu_stats.total_memory / 1024 / 1024 / 1024, 3)
        print(f"GPU: {gpu_stats.name}")
        print(f"Max memory: {max_memory} GB")
        print(f"Memory reserved: {start_memory} GB")
        print("=" * 80)

    # Train!
    trainer_stats = trainer.train()

    # ========================================================================
    # Step 6: Save Model
    # ========================================================================
    print("\n[6/6] Saving model...")
    print("=" * 80)

    # Create output directory
    os.makedirs(output_model_dir, exist_ok=True)

    # Save model and tokenizer
    model.save_pretrained(output_model_dir)
    tokenizer.save_pretrained(output_model_dir)

    print(f"✓ Model saved to: {output_model_dir}")

    # Print summary
    print("\n" + "=" * 80)
    print("Training Complete!")
    print("=" * 80)

    if torch.cuda.is_available():
        used_memory = round(torch.cuda.max_memory_reserved() / 1024 / 1024 / 1024, 3)
        print(f"Peak memory usage: {used_memory} GB")

    print(f"Training time: {trainer_stats.metrics['train_runtime']:.2f} seconds")
    print(f"Samples/second: {trainer_stats.metrics['train_samples_per_second']:.2f}")
    print(f"\nModel saved to: {output_model_dir}")
    print("=" * 80)


if __name__ == "__main__":
    main()
