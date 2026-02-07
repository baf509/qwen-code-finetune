#!/usr/bin/env python3
"""
Split large JSON dataset into smaller chunks for phased training.
"""
import json
import os
import sys

def split_dataset(input_file, output_dir, chunk_size=1000000):
    """
    Split a large JSON dataset into smaller chunks.

    Args:
        input_file: Path to large JSON file
        output_dir: Directory to save chunks
        chunk_size: Number of examples per chunk
    """
    print(f"Reading {input_file}...")

    # Read the full dataset
    with open(input_file, 'r') as f:
        data = json.load(f)

    total_examples = len(data)
    num_chunks = (total_examples + chunk_size - 1) // chunk_size

    print(f"Total examples: {total_examples:,}")
    print(f"Chunk size: {chunk_size:,}")
    print(f"Number of chunks: {num_chunks}")

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Get base name for output files
    base_name = os.path.splitext(os.path.basename(input_file))[0]

    # Split into chunks
    for i in range(num_chunks):
        start_idx = i * chunk_size
        end_idx = min((i + 1) * chunk_size, total_examples)
        chunk_data = data[start_idx:end_idx]

        output_file = os.path.join(output_dir, f"{base_name}_chunk{i+1:02d}.json")

        print(f"\nChunk {i+1}/{num_chunks}:")
        print(f"  Examples: {start_idx:,} to {end_idx:,} ({len(chunk_data):,} examples)")
        print(f"  Saving to: {output_file}")

        with open(output_file, 'w') as f:
            json.dump(chunk_data, f)

        # Get file size
        size_mb = os.path.getsize(output_file) / (1024 * 1024)
        print(f"  File size: {size_mb:.1f} MB")

    print(f"\n✅ Split complete! Created {num_chunks} chunks in {output_dir}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python split_dataset.py <input_file> [output_dir] [chunk_size]")
        print("\nExample:")
        print("  python split_dataset.py ../training_data/atlas_search_index_10m.json")
        sys.exit(1)

    input_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(input_file), "chunks")
    chunk_size = int(sys.argv[3]) if len(sys.argv) > 3 else 1000000

    split_dataset(input_file, output_dir, chunk_size)
