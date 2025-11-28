#!/usr/bin/env python3
"""
Phase 1 Component Demonstrations

This script demonstrates all the Phase 1 components with practical examples.
Run this to understand how each module works.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core import ConfigLoader, ModelRegistry, DatasetManager


def print_header(title):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def demo_config_loader():
    """Demonstrate ConfigLoader functionality."""
    print_header("1. ConfigLoader - Configuration Management")

    config_loader = ConfigLoader("config")

    # Demo 1: List available configurations
    print("📋 Available configuration files:")
    configs = config_loader.list_configs()
    for config in configs:
        print(f"  ✓ {config}.yaml")

    # Demo 2: Load and explore models
    print("\n🤖 Loading models configuration...")
    models_config = config_loader.load_models()
    print(f"Found {len(models_config['models'])} models:")
    for model_id, model_info in models_config['models'].items():
        print(f"  • {model_id}")
        print(f"    - HuggingFace: {model_info['hf_name']}")
        print(f"    - Type: {model_info['type']}")
        print(f"    - Parameters: {model_info['params']}")
        print(f"    - Context Length: {model_info['context_length']}")

    # Demo 3: Load and explore tasks
    print("\n📝 Loading tasks configuration...")
    tasks_config = config_loader.load_tasks()
    print(f"Found {len(tasks_config['tasks'])} tasks:")
    for task_id, task_info in tasks_config['tasks'].items():
        print(f"  • {task_id}")
        print(f"    - Name: {task_info['name']}")
        print(f"    - Description: {task_info['description']}")
        print(f"    - Dataset Format: {task_info['dataset_format']}")
        print(f"    - Output Type: {task_info['output_type']}")

    # Demo 4: Load training profiles
    print("\n⚙️  Loading training profiles...")
    profiles_config = config_loader.load_training_profiles()
    print(f"Found {len(profiles_config['profiles'])} training profiles:")
    for profile_id, profile_info in profiles_config['profiles'].items():
        print(f"  • {profile_id}")
        print(f"    - Description: {profile_info['description']}")
        print(f"    - Max Steps: {profile_info['max_steps']}")
        print(f"    - Batch Size: {profile_info['batch_size']}")
        print(f"    - Learning Rate: {profile_info['learning_rate']}")

    # Demo 5: Get specific values using dot notation
    print("\n🔍 Accessing specific values with dot notation...")
    batch_size = config_loader.get('training_profiles', 'profiles.standard.batch_size')
    print(f"Standard profile batch size: {batch_size}")

    lr = config_loader.get('training_profiles', 'profiles.production.learning_rate')
    print(f"Production profile learning rate: {lr}")

    # Demo 6: Validate configurations
    print("\n✅ Validating configurations...")
    valid_model = config_loader.validate_model('qwen2.5-coder-7b')
    print(f"'qwen2.5-coder-7b' exists: {valid_model}")

    invalid_model = config_loader.validate_model('nonexistent-model')
    print(f"'nonexistent-model' exists: {invalid_model}")

    valid_task = config_loader.validate_task('atlas_search_index')
    print(f"'atlas_search_index' exists: {valid_task}")

    valid_profile = config_loader.validate_profile('quick_test')
    print(f"'quick_test' profile exists: {valid_profile}")

    # Demo 7: Caching demonstration
    print("\n💾 Cache demonstration...")
    print("ConfigLoader automatically caches loaded configurations")
    print(f"Current cache contains {len(config_loader._cache)} entries")
    print("Cache keys:", list(config_loader._cache.keys()))

    return config_loader


def demo_model_registry(config_loader):
    """Demonstrate ModelRegistry functionality."""
    print_header("2. ModelRegistry - Model Management")

    model_registry = ModelRegistry(config_loader)

    # Demo 1: List all available models
    print("🤖 Available models in registry:")
    models = model_registry.list_models()
    for i, model_id in enumerate(models, 1):
        print(f"  {i}. {model_id}")

    # Demo 2: Get detailed model information
    print("\n📊 Detailed information for 'qwen2.5-coder-7b':")
    model_info = model_registry.get_model_info('qwen2.5-coder-7b')
    for key, value in model_info.items():
        print(f"  {key}: {value}")

    # Demo 3: Get LoRA configuration
    print("\n🔧 LoRA configuration:")
    lora_config = model_registry.get_lora_config()
    print(f"  Rank (r): {lora_config['r']}")
    print(f"  Alpha: {lora_config['alpha']}")
    print(f"  Dropout: {lora_config['dropout']}")
    print(f"  Target modules: {lora_config['target_modules']}")

    # Demo 4: Get recommended batch size
    print("\n📦 Recommended batch sizes:")
    for model_id in ['qwen2.5-coder-7b', 'qwen3-8b', 'deepseek-coder-7b']:
        batch_size = model_registry.get_recommended_batch_size(model_id)
        print(f"  {model_id}: {batch_size}")

    # Demo 5: Show model loading parameters (without actually loading)
    print("\n⚙️  Model loading configuration:")
    model_info = model_registry.get_model_info('qwen2.5-coder-7b')
    print(f"  HuggingFace path: {model_info['hf_name']}")
    print(f"  Context length: {model_info['context_length']}")
    print(f"  Load in 4-bit: True")
    print(f"  Note: Actual model loading skipped in demo (requires GPU)")

    return model_registry


def demo_dataset_manager(config_loader):
    """Demonstrate DatasetManager functionality."""
    print_header("3. DatasetManager - Dataset Handling")

    dataset_manager = DatasetManager(config_loader, "training_data")

    # Demo 1: List all available datasets
    print("📁 Available datasets:")
    datasets = dataset_manager.list_datasets()
    if datasets:
        for i, dataset in enumerate(datasets, 1):
            print(f"  {i}. {dataset}")
    else:
        print("  No datasets found in training_data/")

    # Demo 2: Get task configuration
    print("\n📋 Task configuration for 'atlas_search_index':")
    task_config = dataset_manager.get_task_config('atlas_search_index')
    print(f"  Name: {task_config['name']}")
    print(f"  Description: {task_config['description']}")
    print(f"  Dataset format: {task_config['dataset_format']}")
    print(f"  Datasets directory: {task_config['datasets_dir']}")
    print(f"  System prompt: {task_config['system_prompt'][:50]}...")

    # Demo 3: Get dataset info (without loading full dataset)
    print("\n📊 Dataset information:")
    if datasets:
        example_dataset = datasets[0]
        info = dataset_manager.get_dataset_info(f"training_data/{example_dataset}")
        print(f"  File: {example_dataset}")
        print(f"  Size: {info['size']} examples")
        print(f"  Format: {info['format']}")

    # Demo 4: Load and validate a small dataset
    print("\n✅ Loading and validating example dataset...")
    example_dataset = dataset_manager.load_dataset_file('training_data/example_qa_pairs.json')
    print(f"  Loaded {len(example_dataset)} examples")

    # Demo 5: Detect dataset format
    print("\n🔍 Format detection:")
    detected_format = dataset_manager.detect_format(example_dataset)
    print(f"  Detected format: {detected_format}")

    # Demo 6: Validate dataset
    print("\n✔️  Dataset validation:")
    validation = dataset_manager.validate_dataset(example_dataset, 'atlas_search_index')
    print(f"  Valid: {validation['valid']}")
    print(f"  Format: {validation['format']}")
    print(f"  Size: {validation['size']} examples")
    if validation['errors']:
        print(f"  Errors: {validation['errors']}")
    if validation['warnings']:
        print(f"  Warnings:")
        for warning in validation['warnings']:
            print(f"    - {warning}")

    # Demo 7: Format dataset for training
    print("\n🎨 Formatting dataset for training...")
    formatted = dataset_manager.format_for_training(
        example_dataset,
        'atlas_search_index'
    )
    print(f"  Original columns: {example_dataset.column_names}")
    print(f"  Formatted columns: {formatted.column_names}")
    print(f"\n  Sample formatted text:")
    print("  " + "-" * 76)
    sample_text = formatted[0]['text']
    # Show first 300 characters
    print("  " + sample_text[:300].replace("\n", "\n  "))
    print("  " + "..." if len(sample_text) > 300 else "")
    print("  " + "-" * 76)

    return dataset_manager


def demo_unified_training_script():
    """Demonstrate the unified training script features."""
    print_header("4. Unified Training Script - train_unified.py")

    print("🚀 The unified training script supports:")
    print("\n1️⃣  Command-line arguments:")
    print("  • --task: Choose from configured tasks")
    print("  • --model: Choose from configured models")
    print("  • --dataset: Specify dataset filename")
    print("  • --profile: Choose training profile")
    print("  • --output-name: Custom output directory name")

    print("\n2️⃣  Parameter overrides:")
    print("  • --max-steps: Override max training steps")
    print("  • --batch-size: Override batch size")
    print("  • --learning-rate: Override learning rate")

    print("\n3️⃣  Example commands:")
    print("\n  Quick test (20 steps):")
    print("  $ python scripts/train_unified.py \\")
    print("      --task atlas_search_index \\")
    print("      --model qwen2.5-coder-7b \\")
    print("      --dataset combined_training_data_10k.json \\")
    print("      --profile quick_test")

    print("\n  Standard training (500 steps):")
    print("  $ python scripts/train_unified.py \\")
    print("      --task atlas_search_index \\")
    print("      --model qwen2.5-coder-7b \\")
    print("      --dataset combined_training_data_10k.json \\")
    print("      --profile standard")

    print("\n  Production training (5000 steps):")
    print("  $ python scripts/train_unified.py \\")
    print("      --task atlas_search_index \\")
    print("      --model qwen2.5-coder-7b \\")
    print("      --dataset combined_training_data_10k.json \\")
    print("      --profile production")

    print("\n  Custom parameters:")
    print("  $ python scripts/train_unified.py \\")
    print("      --task atlas_search_index \\")
    print("      --model qwen3-8b \\")
    print("      --dataset combined_training_data_10k.json \\")
    print("      --profile standard \\")
    print("      --max-steps 1000 \\")
    print("      --batch-size 8 \\")
    print("      --learning-rate 0.0001 \\")
    print("      --output-name qwen8b-experiment-v1")

    print("\n4️⃣  Training workflow (6 steps):")
    print("  [1/6] Loading configuration...")
    print("  [2/6] Loading model...")
    print("  [3/6] Loading dataset...")
    print("  [4/6] Configuring training...")
    print("  [5/6] Starting training...")
    print("  [6/6] Saving model...")


def demo_task_framework():
    """Demonstrate the task framework."""
    print_header("5. Task Framework - BaseTask Abstract Class")

    print("🏗️  Task framework provides:")
    print("\n1️⃣  Abstract base class (BaseTask):")
    print("  • Standardized interface for all tasks")
    print("  • Common utilities (JSON extraction, validation)")
    print("  • Ready for Phase 2 implementations")

    print("\n2️⃣  Methods to implement:")
    print("  • validate_output(output: str) -> Dict[str, Any]")
    print("    - Validates model output for the task")
    print("    - Returns validation results with errors/warnings")

    print("  • compute_metrics(predictions, ground_truth) -> Dict[str, float]")
    print("    - Computes task-specific evaluation metrics")
    print("    - Returns metric scores")

    print("\n3️⃣  Built-in utilities:")
    print("  • extract_json_from_text(text: str) -> Optional[Dict]")
    print("    - Extracts JSON from markdown code blocks")
    print("    - Handles various JSON formatting")

    print("\n4️⃣  Ready for Phase 2 task implementations:")
    print("  • AtlasSearchIndexTask")
    print("    - JSON schema validation")
    print("    - Field type checking")
    print("    - Analyzer validation")

    print("  • AtlasSearchQueryTask")
    print("    - Query syntax validation")
    print("    - Operator validation")

    print("  • MQLQueryTask")
    print("    - Pipeline stage validation")
    print("    - MQL syntax checking")


def demo_configuration_benefits():
    """Demonstrate the benefits of YAML configuration."""
    print_header("6. YAML Configuration Benefits")

    print("🎯 Key advantages of the configuration system:")

    print("\n1️⃣  Add models without code changes:")
    print("  Edit config/models.yaml:")
    print("  ```yaml")
    print("  my-new-model:")
    print("    hf_name: \"organization/model-name\"")
    print("    type: code-specialized")
    print("    params: 7B")
    print("    context_length: 4096")
    print("  ```")
    print("  Then use: --model my-new-model")

    print("\n2️⃣  Create custom training profiles:")
    print("  Edit config/training_profiles.yaml:")
    print("  ```yaml")
    print("  my_profile:")
    print("    description: \"My custom profile\"")
    print("    max_steps: 1000")
    print("    batch_size: 4")
    print("    learning_rate: 0.0002")
    print("  ```")
    print("  Then use: --profile my_profile")

    print("\n3️⃣  Define new tasks:")
    print("  Edit config/tasks.yaml:")
    print("  ```yaml")
    print("  my_new_task:")
    print("    name: \"My New Task\"")
    print("    description: \"What it does\"")
    print("    system_prompt: \"You are...\"")
    print("    dataset_format: \"instruction\"")
    print("  ```")
    print("  Then use: --task my_new_task")

    print("\n4️⃣  Version control friendly:")
    print("  • Track configuration changes in git")
    print("  • Share configs across teams")
    print("  • Easy to diff and review")

    print("\n5️⃣  No recompilation needed:")
    print("  • Just edit YAML and run")
    print("  • No Python code changes")
    print("  • Faster iteration")


def main():
    """Run all demonstrations."""
    print("\n" + "🎭" * 40)
    print("  PHASE 1 COMPONENT DEMONSTRATIONS")
    print("  Complete walkthrough of all Phase 1 features")
    print("🎭" * 40)

    try:
        # Demo 1: ConfigLoader
        config_loader = demo_config_loader()
        input("\n⏸️  Press Enter to continue to ModelRegistry demo...")

        # Demo 2: ModelRegistry
        model_registry = demo_model_registry(config_loader)
        input("\n⏸️  Press Enter to continue to DatasetManager demo...")

        # Demo 3: DatasetManager
        dataset_manager = demo_dataset_manager(config_loader)
        input("\n⏸️  Press Enter to continue to Training Script demo...")

        # Demo 4: Unified Training Script
        demo_unified_training_script()
        input("\n⏸️  Press Enter to continue to Task Framework demo...")

        # Demo 5: Task Framework
        demo_task_framework()
        input("\n⏸️  Press Enter to continue to Configuration Benefits...")

        # Demo 6: Configuration Benefits
        demo_configuration_benefits()

        # Summary
        print_header("✅ Demonstration Complete!")
        print("You've seen all Phase 1 components in action:")
        print("  1. ✅ ConfigLoader - Configuration management")
        print("  2. ✅ ModelRegistry - Model management")
        print("  3. ✅ DatasetManager - Dataset handling")
        print("  4. ✅ Unified Training Script - Easy training")
        print("  5. ✅ Task Framework - Extensible architecture")
        print("  6. ✅ YAML Configuration - No-code customization")

        print("\n🚀 You're ready to:")
        print("  • Use the unified training script")
        print("  • Add your own models and tasks")
        print("  • Create custom training profiles")
        print("  • Proceed to Phase 2 (task implementations)")

        print("\n📚 Documentation:")
        print("  • QUICK_REFERENCE.md - Command cheat sheet")
        print("  • PHASE1_IMPLEMENTATION.md - Full technical docs")
        print("  • PHASE1_TEST_RESULTS.md - Test results and validation")

    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error during demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
