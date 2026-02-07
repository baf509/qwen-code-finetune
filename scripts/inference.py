#!/usr/bin/env python3
"""
Inference script for Qwen models using ModelRegistry.

Supports:
- Loading base models from HuggingFace via model ID
- Loading fine-tuned models from local checkpoint paths
- Single prompt mode or interactive mode
"""

import sys
import os
import argparse
import torch

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.model_registry import ModelRegistry


def generate_response(model, tokenizer, prompt, max_new_tokens=512):
    """
    Generate a response from the model.

    Args:
        model: The language model
        tokenizer: The tokenizer
        prompt: User prompt
        max_new_tokens: Maximum tokens to generate

    Returns:
        Generated response text
    """
    # Format the prompt using Qwen's chat template
    messages = [
        {"role": "system", "content": "You are a helpful coding assistant."},
        {"role": "user", "content": prompt}
    ]

    # Apply chat template
    formatted_prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    # Tokenize
    inputs = tokenizer(formatted_prompt, return_tensors="pt").to("cuda")

    # Generate
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            use_cache=True,
        )

    # Decode and extract only the response (not the prompt)
    full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Extract just the assistant's response
    if "<|im_start|>assistant" in full_response:
        response = full_response.split("<|im_start|>assistant")[-1]
        response = response.replace("<|im_end|>", "").strip()
    else:
        # Fallback: just remove the prompt
        response = full_response[len(formatted_prompt):].strip()

    return response


def interactive_mode(model, tokenizer, max_tokens=512):
    """
    Run in interactive mode.

    Args:
        model: The language model
        tokenizer: The tokenizer
        max_tokens: Maximum tokens to generate
    """
    print("\n" + "=" * 80)
    print("Interactive Mode - Type 'exit' or 'quit' to stop")
    print("=" * 80 + "\n")

    while True:
        try:
            prompt = input("\nYou: ").strip()

            if prompt.lower() in ['exit', 'quit', 'q']:
                print("Goodbye!")
                break

            if not prompt:
                continue

            print("\nAssistant: ", end="", flush=True)
            response = generate_response(model, tokenizer, prompt, max_new_tokens=max_tokens)
            print(response)

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Test Qwen models with ModelRegistry",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test base model
  python scripts/inference.py --model qwen2.5-coder-7b --prompt "Write a hello world function"

  # Test larger model
  python scripts/inference.py --model qwen2.5-coder-32b --prompt "Explain async/await"

  # Test fine-tuned model
  python scripts/inference.py --model qwen2.5-coder-7b --checkpoint models/qwen2.5-coder-7b_atlas_search_index_final --prompt "Create an Atlas Search index"

  # Interactive mode
  python scripts/inference.py --model qwen2.5-coder-7b --interactive

  # List available models
  python scripts/inference.py --list-models
"""
    )

    parser.add_argument(
        '--model',
        type=str,
        default='qwen2.5-coder-7b',
        help='Model ID from registry (e.g., qwen2.5-coder-7b, qwen2.5-coder-32b, qwen3-14b)'
    )
    parser.add_argument(
        '--checkpoint',
        type=str,
        default=None,
        help='Path to fine-tuned model checkpoint (optional, uses base model if not provided)'
    )
    parser.add_argument(
        '--prompt',
        type=str,
        default=None,
        help='Single prompt to test (skips interactive mode)'
    )
    parser.add_argument(
        '--max-new-tokens',
        type=int,
        default=512,
        help='Maximum number of tokens to generate (default: 512)'
    )
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Start in interactive mode'
    )
    parser.add_argument(
        '--list-models',
        action='store_true',
        help='List all available models and exit'
    )

    return parser.parse_args()


def main():
    """Main function."""
    args = parse_args()

    # Get project root directory (parent of scripts/)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_dir = os.path.join(project_root, "config")

    # Initialize model registry with correct config path
    from core.config_loader import ConfigLoader
    config_loader = ConfigLoader(config_dir=config_dir)
    registry = ModelRegistry(config_loader=config_loader)

    # Handle --list-models
    if args.list_models:
        print("\n" + "=" * 80)
        print("Available Models")
        print("=" * 80)
        for model_name in registry.list_models():
            registry.print_model_info(model_name)
        return

    print("=" * 80)
    print("Qwen Model Inference")
    print("=" * 80)
    print(f"Model: {args.model}")

    if args.checkpoint:
        print(f"Checkpoint: {args.checkpoint}")

    # Load model
    try:
        if args.checkpoint:
            # Load fine-tuned model from checkpoint
            print(f"\nLoading fine-tuned model from checkpoint...")
            model, tokenizer = registry.load_fine_tuned_model(
                model_path=args.checkpoint,
                max_seq_length=None  # Uses model default
            )
        else:
            # Load base model from HuggingFace
            print(f"\nLoading base model from HuggingFace...")
            model, tokenizer = registry.load_model(
                model_name=args.model,
                max_seq_length=None  # Uses model default
            )

        # Prepare for inference
        model = registry.prepare_for_inference(model)

    except ValueError as e:
        print(f"\nError: {e}")
        print("\nUse --list-models to see available models")
        return
    except FileNotFoundError as e:
        print(f"\nError: {e}")
        return
    except Exception as e:
        print(f"\nError loading model: {e}")
        import traceback
        traceback.print_exc()
        return

    # Single prompt mode
    if args.prompt:
        print("\n" + "=" * 80)
        print("Single Prompt Generation")
        print("=" * 80)
        print(f"\nPrompt: {args.prompt}\n")
        print("Response:")

        try:
            response = generate_response(
                model,
                tokenizer,
                args.prompt,
                max_new_tokens=args.max_new_tokens
            )
            print(response)
        except Exception as e:
            print(f"Error during generation: {e}")
            import traceback
            traceback.print_exc()

        return

    # Interactive mode
    if args.interactive:
        interactive_mode(model, tokenizer, max_tokens=args.max_new_tokens)
        return

    # Default: example prompt + offer interactive mode
    example_prompt = "Write a Python function to calculate the factorial of a number."

    print("\n" + "=" * 80)
    print("Example Generation")
    print("=" * 80)
    print(f"\nPrompt: {example_prompt}\n")
    print("Response:")

    try:
        response = generate_response(model, tokenizer, example_prompt)
        print(response)
    except Exception as e:
        print(f"Error during generation: {e}")
        import traceback
        traceback.print_exc()
        return

    # Ask if user wants interactive mode
    print("\n" + "=" * 80)
    user_input = input("Start interactive mode? (y/n): ").strip().lower()

    if user_input == 'y':
        interactive_mode(model, tokenizer, max_tokens=args.max_new_tokens)
    else:
        print("Done!")


if __name__ == "__main__":
    main()
