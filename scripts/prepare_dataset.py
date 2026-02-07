#!/usr/bin/env python3
"""
Dataset preparation script
Use this to prepare your custom dataset for fine-tuning
"""

import json
from datasets import Dataset, DatasetDict


def create_sample_dataset():
    """
    Create a sample dataset in the correct format.
    Modify this function to prepare your own dataset.
    """

    # Example data structure - modify according to your needs
    data = [
        {
            "instruction": "Write a Python function to reverse a string.",
            "input": "",
            "output": """def reverse_string(s):
    return s[::-1]

# Example usage:
result = reverse_string("hello")
print(result)  # Output: "olleh"
"""
        },
        {
            "instruction": "Create a function that checks if a number is prime.",
            "input": "",
            "output": """def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

# Example usage:
print(is_prime(17))  # Output: True
print(is_prime(4))   # Output: False
"""
        },
        {
            "instruction": "Fix this code",
            "input": "def add_numbers(a, b)\n    return a + b",
            "output": """def add_numbers(a, b):
    return a + b

# The issue was a missing colon (:) after the function parameters.
"""
        },
    ]

    return data


def save_dataset_json(data, filepath):
    """Save dataset to JSON file"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Dataset saved to: {filepath}")


def save_dataset_huggingface(data, filepath):
    """Save dataset in HuggingFace format"""
    dataset = Dataset.from_list(data)
    dataset.save_to_disk(filepath)
    print(f"HuggingFace dataset saved to: {filepath}")


def load_custom_data(filepath):
    """
    Load your custom data from a file.
    Modify this to match your data format.
    """
    # Example: Load from JSON
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data


def validate_dataset(data):
    """Validate that the dataset has the correct format"""
    required_keys = ["instruction", "input", "output"]

    for idx, item in enumerate(data):
        for key in required_keys:
            if key not in item:
                print(f"Warning: Item {idx} missing key '{key}'")
                return False

    print(f"Dataset validation passed! {len(data)} examples found.")
    return True


def main():
    print("=" * 80)
    print("Dataset Preparation")
    print("=" * 80)

    # Create sample dataset
    print("\n[1/3] Creating sample dataset...")
    data = create_sample_dataset()

    # Validate
    print("\n[2/3] Validating dataset...")
    if not validate_dataset(data):
        print("Dataset validation failed!")
        return

    # Save
    print("\n[3/3] Saving dataset...")
    save_dataset_json(data, "../data/sample_dataset.json")
    save_dataset_huggingface(data, "../data/sample_dataset_hf")

    print("\n" + "=" * 80)
    print("Dataset preparation complete!")
    print("=" * 80)
    print("\nYou can now use this dataset in your fine-tuning script by:")
    print("1. Loading from JSON: load_dataset('json', data_files='../data/sample_dataset.json')")
    print("2. Loading from disk: load_dataset('../data/sample_dataset_hf')")
    print("\nModify this script to prepare your own custom dataset.")


if __name__ == "__main__":
    main()
