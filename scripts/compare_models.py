#!/usr/bin/env python3
"""
Model Comparison Script
Compare responses from different fine-tuned models on the same prompts
"""

import torch
import argparse
import os
import json
from unsloth import FastLanguageModel
from datetime import datetime

# Configuration
MAX_SEQ_LENGTH = 2048
DTYPE = None
LOAD_IN_4BIT = True


def load_model(model_path):
    """Load a fine-tuned model"""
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


def generate_response(model, tokenizer, prompt, max_new_tokens=512, temperature=0.7):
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
            temperature=temperature,
            top_p=0.9,
            do_sample=True,
            use_cache=True,
        )

    # Decode and extract only the response (not the prompt)
    full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    response = full_response.split("<|im_start|>assistant\n")[-1]

    return response


def compare_models(model_paths, prompts, output_file=None, max_new_tokens=512):
    """Compare multiple models on the same prompts"""

    results = {
        "timestamp": datetime.now().isoformat(),
        "models": model_paths,
        "comparisons": []
    }

    # Load all models
    models = {}
    for path in model_paths:
        if not os.path.exists(path):
            print(f"Warning: Model not found at {path}, skipping...")
            continue

        model_name = os.path.basename(path)
        models[model_name] = load_model(path)
        print()

    if not models:
        print("Error: No valid models found!")
        return

    print("=" * 80)
    print(f"Comparing {len(models)} models on {len(prompts)} prompts")
    print("=" * 80)

    # Compare each prompt
    for i, prompt in enumerate(prompts, 1):
        print(f"\n{'=' * 80}")
        print(f"Prompt {i}/{len(prompts)}")
        print(f"{'=' * 80}")
        print(f"\n{prompt}\n")

        comparison = {
            "prompt": prompt,
            "responses": {}
        }

        for model_name, (model, tokenizer) in models.items():
            print(f"\n--- {model_name} ---")
            response = generate_response(model, tokenizer, prompt, max_new_tokens=max_new_tokens)
            print(response)
            comparison["responses"][model_name] = response

        results["comparisons"].append(comparison)

    # Save results if output file specified
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n\nResults saved to: {output_file}")

    return results


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Compare responses from different fine-tuned models"
    )
    parser.add_argument(
        '--models',
        type=str,
        nargs='+',
        required=True,
        help='Paths to model directories to compare (space-separated)'
    )
    parser.add_argument(
        '--prompts',
        type=str,
        nargs='+',
        help='Prompts to test (space-separated)'
    )
    parser.add_argument(
        '--prompts-file',
        type=str,
        help='JSON file containing prompts (array of strings)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output JSON file to save comparison results'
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
    print("Qwen Model Comparison Tool")
    print("=" * 80)

    # Get prompts
    prompts = []
    if args.prompts:
        prompts = args.prompts
    elif args.prompts_file:
        if not os.path.exists(args.prompts_file):
            print(f"Error: Prompts file not found: {args.prompts_file}")
            return
        with open(args.prompts_file, 'r') as f:
            data = json.load(f)
            if isinstance(data, list):
                prompts = data
            else:
                print("Error: Prompts file must contain a JSON array of strings")
                return
    else:
        # Default prompts for MongoDB Atlas Search
        prompts = [
            "Create a search index on the 'products' collection for the 'name' field with default settings.",
            "How do I create an Atlas Search index for a numeric field called 'price'?",
            "Explain how to create a compound index mapping for both string and numeric fields."
        ]
        print("\nNo prompts provided, using default MongoDB Atlas Search prompts\n")

    # Run comparison
    compare_models(args.models, prompts, output_file=args.output, max_new_tokens=args.max_tokens)


if __name__ == "__main__":
    main()
