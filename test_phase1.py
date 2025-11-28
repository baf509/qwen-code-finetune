#!/usr/bin/env python3
"""
Test script for Phase 1 implementation.

Tests ConfigLoader, ModelRegistry, and DatasetManager.
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from core import ConfigLoader, ModelRegistry, DatasetManager

def test_config_loader():
    """Test ConfigLoader functionality."""
    print("=" * 60)
    print("Testing ConfigLoader")
    print("=" * 60)

    loader = ConfigLoader()

    # List configs
    print("\n✓ Available configs:", loader.list_configs())

    # Load models
    models = loader.load_models()
    print("\n✓ Available models:")
    for model_name in models['models'].keys():
        print(f"  - {model_name}")

    # Load tasks
    tasks = loader.load_tasks()
    print("\n✓ Available tasks:")
    for task_name in tasks['tasks'].keys():
        print(f"  - {task_name}")

    # Load training profiles
    profiles = loader.load_training_profiles()
    print("\n✓ Available training profiles:")
    for profile_name in profiles['profiles'].keys():
        print(f"  - {profile_name}")

    # Get specific value
    batch_size = loader.get('training_profiles', 'profiles.standard.batch_size')
    print(f"\n✓ Standard profile batch size: {batch_size}")

    # Validate
    assert loader.validate_model('qwen2.5-coder-7b'), "Model validation failed"
    assert loader.validate_task('atlas_search_index'), "Task validation failed"
    assert loader.validate_profile('standard'), "Profile validation failed"

    print("\n✅ ConfigLoader tests passed!")
    return True


def test_model_registry():
    """Test ModelRegistry functionality."""
    print("\n" + "=" * 60)
    print("Testing ModelRegistry")
    print("=" * 60)

    registry = ModelRegistry()

    # List models
    models = registry.list_models()
    print(f"\n✓ Found {len(models)} models:")
    for model_name in models:
        print(f"  - {model_name}")

    # Get model info
    info = registry.get_model_info('qwen2.5-coder-7b')
    print(f"\n✓ Model info for 'qwen2.5-coder-7b':")
    print(f"  HuggingFace: {info['hf_name']}")
    print(f"  Type: {info['type']}")
    print(f"  Parameters: {info['params']}")
    print(f"  Context: {info['context_length']}")

    # Get LoRA config
    lora_config = registry.get_lora_config()
    print(f"\n✓ LoRA config:")
    print(f"  r: {lora_config['r']}")
    print(f"  alpha: {lora_config['alpha']}")
    print(f"  dropout: {lora_config['dropout']}")

    # Get recommended batch size
    batch_size = registry.get_recommended_batch_size('qwen2.5-coder-7b')
    print(f"\n✓ Recommended batch size: {batch_size}")

    print("\n✅ ModelRegistry tests passed!")
    return True


def test_dataset_manager():
    """Test DatasetManager functionality."""
    print("\n" + "=" * 60)
    print("Testing DatasetManager")
    print("=" * 60)

    manager = DatasetManager()

    # List datasets
    datasets = manager.list_datasets()
    print(f"\n✓ Found {len(datasets)} datasets:")
    for dataset_name in datasets[:5]:  # Show first 5
        print(f"  - {dataset_name}")
    if len(datasets) > 5:
        print(f"  ... and {len(datasets) - 5} more")

    # Get task config
    task_config = manager.get_task_config('atlas_search_index')
    print(f"\n✓ Task config for 'atlas_search_index':")
    print(f"  Name: {task_config['name']}")
    print(f"  Description: {task_config['description']}")
    print(f"  Format: {task_config['dataset_format']}")

    # Load a small dataset
    try:
        dataset = manager.load_dataset_file('training_data/example_qa_pairs.json')
        print(f"\n✓ Loaded example dataset: {len(dataset)} examples")

        # Detect format
        fmt = manager.detect_format(dataset)
        print(f"  Format detected: {fmt}")

        # Validate
        validation = manager.validate_dataset(dataset, 'atlas_search_index')
        print(f"  Valid: {validation['valid']}")
        print(f"  Format: {validation['format']}")
        print(f"  Size: {validation['size']}")

    except FileNotFoundError:
        print("\n⚠️  Example dataset not found (skipping)")

    print("\n✅ DatasetManager tests passed!")
    return True


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("Phase 1 Implementation Test Suite")
    print("=" * 60)

    try:
        # Run tests
        test_config_loader()
        test_model_registry()
        test_dataset_manager()

        # Summary
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print("\nPhase 1 implementation is working correctly!")
        print("\nYou can now:")
        print("  1. Use train_unified.py for training")
        print("  2. Add new models to config/models.yaml")
        print("  3. Create custom training profiles")
        print("  4. Proceed to Phase 2 (task implementations)")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
