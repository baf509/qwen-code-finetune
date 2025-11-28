#!/usr/bin/env python3
"""
Inference script for fine-tuned Qwen models
Use this to test your fine-tuned models
"""

import torch
import argparse
import os
from unsloth import FastLanguageModel

# Configuration
DEFAULT_MODEL_PATH = "../models/qwen2.5-coder-7b-lora"  # Default path to fine-tuned model
MAX_SEQ_LENGTH = 2048
DTYPE = None
LOAD_IN_4BIT = True


def load_model(model_path):
    """Load the fine-tuned model"""
    print(f"Loading model from: {model_path}")

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_path,
        max_seq_length=MAX_SEQ_LENGTH,
        dtype=DTYPE,
        load_in_4bit=LOAD_IN_4BIT,
    )

    # Enable native 2x faster inference
    FastLanguageModel.for_inference(model)

    print("Model loaded successfully!")
    return model, tokenizer


def generate_response(model, tokenizer, prompt, max_new_tokens=512):
    """Generate a response from the model"""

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
    response = full_response.split("<|im_start|>assistant\n")[-1]

    return response


def interactive_mode(model, tokenizer):
    """Run in interactive mode"""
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
            response = generate_response(model, tokenizer, prompt)
            print(response)

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description="Test fine-tuned Qwen models")
    parser.add_argument(
        '--model-path',
        type=str,
        default=DEFAULT_MODEL_PATH,
        help=f'Path to fine-tuned model directory (default: {DEFAULT_MODEL_PATH})'
    )
    parser.add_argument(
        '--prompt',
        type=str,
        default=None,
        help='Single prompt to test (skips interactive mode)'
    )
    parser.add_argument(
        '--max-tokens',
        type=int,
        default=512,
        help='Maximum number of tokens to generate (default: 512)'
    )
    return parser.parse_args()


def main():
    """Main function"""
    args = parse_args()

    print("=" * 80)
    print("Qwen Fine-tuned Model - Inference")
    print("=" * 80)
    print(f"Model path: {args.model_path}")

    # Check if model exists
    if not os.path.exists(args.model_path):
        print(f"\nError: Model not found at {args.model_path}")
        print("\nAvailable models:")
        models_dir = "../models"
        if os.path.exists(models_dir):
            for item in os.listdir(models_dir):
                if os.path.isdir(os.path.join(models_dir, item)):
                    print(f"  - {item}")
        return

    # Load the model
    model, tokenizer = load_model(args.model_path)

    # If a single prompt is provided, run it and exit
    if args.prompt:
        print("\n" + "=" * 80)
        print("Single Prompt Generation")
        print("=" * 80)
        print(f"\nPrompt: {args.prompt}\n")
        print("Response:")
        response = generate_response(model, tokenizer, args.prompt, max_new_tokens=args.max_tokens)
        print(response)
        return

    # Example prompt
    example_prompt = "Write a Python function to calculate the factorial of a number."

    print("\n" + "=" * 80)
    print("Example Generation")
    print("=" * 80)
    print(f"\nPrompt: {example_prompt}\n")
    print("Response:")
    response = generate_response(model, tokenizer, example_prompt)
    print(response)

    # Ask if user wants interactive mode
    print("\n" + "=" * 80)
    user_input = input("Start interactive mode? (y/n): ").strip().lower()

    if user_input == 'y':
        interactive_mode(model, tokenizer)
    else:
        print("Done!")


if __name__ == "__main__":
    main()
