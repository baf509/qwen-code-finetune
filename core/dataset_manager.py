#!/usr/bin/env python3
"""
Dataset manager for handling training and evaluation datasets.

Manages datasets across multiple tasks with validation and formatting.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from datasets import load_dataset, Dataset

from .config_loader import ConfigLoader


class DatasetManager:
    """Manage datasets for training and evaluation."""

    def __init__(
        self,
        config_loader: Optional[ConfigLoader] = None,
        datasets_root: str = "training_data"
    ):
        """
        Initialize dataset manager.

        Args:
            config_loader: ConfigLoader instance
            datasets_root: Root directory for datasets
        """
        self.config_loader = config_loader or ConfigLoader()
        self.datasets_root = Path(datasets_root)
        self.tasks_config = self.config_loader.load_tasks()

    def list_datasets(self, task: Optional[str] = None) -> List[str]:
        """
        List available datasets.

        Args:
            task: Filter by task (None for all datasets)

        Returns:
            List of dataset filenames
        """
        if task:
            task_config = self.get_task_config(task)
            datasets_dir = Path(task_config.get('datasets_dir', 'training_data'))
        else:
            datasets_dir = self.datasets_root

        if not datasets_dir.exists():
            return []

        datasets = []
        for file in datasets_dir.glob('*.json'):
            datasets.append(file.name)

        return sorted(datasets)

    def get_task_config(self, task_name: str) -> Dict[str, Any]:
        """
        Get configuration for a specific task.

        Args:
            task_name: Name of the task

        Returns:
            Task configuration dictionary

        Raises:
            ValueError: If task not found
        """
        tasks = self.tasks_config.get('tasks', {})
        if task_name not in tasks:
            available = ", ".join(tasks.keys())
            raise ValueError(
                f"Task '{task_name}' not found. "
                f"Available tasks: {available}"
            )

        return tasks[task_name]

    def load_dataset_file(self, filepath: str) -> Dataset:
        """
        Load a dataset from JSON file.

        Args:
            filepath: Path to JSON dataset file

        Returns:
            HuggingFace Dataset object

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Dataset file not found: {filepath}")

        print(f"Loading dataset from: {filepath}")
        dataset = load_dataset('json', data_files=str(filepath), split='train')
        print(f"Dataset size: {len(dataset)} examples")

        return dataset

    def load_dataset(self, task: str, dataset_name: str) -> Dataset:
        """
        Load a dataset for a specific task.

        Args:
            task: Task name
            dataset_name: Dataset filename (with or without .json)

        Returns:
            Loaded dataset

        Example:
            >>> manager = DatasetManager()
            >>> dataset = manager.load_dataset('atlas_search_index', 'combined_training_data_10k.json')
        """
        task_config = self.get_task_config(task)

        # Use task-specific datasets_dir if it's an absolute path or exists,
        # otherwise use the configured datasets_root
        task_datasets_dir = task_config.get('datasets_dir', 'training_data')
        if Path(task_datasets_dir).is_absolute() and Path(task_datasets_dir).exists():
            datasets_dir = Path(task_datasets_dir)
        elif Path(task_datasets_dir).exists():
            datasets_dir = Path(task_datasets_dir)
        else:
            # Use the root datasets directory
            datasets_dir = self.datasets_root

        # Add .json extension if not present
        if not dataset_name.endswith('.json'):
            dataset_name = f"{dataset_name}.json"

        dataset_path = datasets_dir / dataset_name
        return self.load_dataset_file(dataset_path)

    def detect_format(self, dataset: Dataset) -> str:
        """
        Auto-detect dataset format.

        Args:
            dataset: Dataset to analyze

        Returns:
            Format name ('qa', 'instruction', or 'unknown')
        """
        if len(dataset) == 0:
            return 'unknown'

        columns = dataset.column_names
        first_item = dataset[0]

        if 'question' in columns and 'response' in columns:
            return 'qa'
        elif 'instruction' in columns and 'output' in columns:
            return 'instruction'
        elif 'question' in first_item and 'response' in first_item:
            return 'qa'
        elif 'instruction' in first_item and 'output' in first_item:
            return 'instruction'
        else:
            return 'unknown'

    def validate_dataset(self, dataset: Dataset, task: str) -> Dict[str, Any]:
        """
        Validate dataset format and content.

        Args:
            dataset: Dataset to validate
            task: Task name

        Returns:
            Validation result dictionary with 'valid', 'errors', and 'warnings'
        """
        result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'format': None,
            'size': len(dataset)
        }

        # Check if empty
        if len(dataset) == 0:
            result['valid'] = False
            result['errors'].append("Dataset is empty")
            return result

        # Detect format
        dataset_format = self.detect_format(dataset)
        result['format'] = dataset_format

        if dataset_format == 'unknown':
            result['valid'] = False
            result['errors'].append(
                "Unknown dataset format. Expected 'question'/'response' or "
                "'instruction'/'input'/'output' fields"
            )
            return result

        # Validate required fields for detected format
        first_item = dataset[0]

        if dataset_format == 'qa':
            if 'question' not in first_item or 'response' not in first_item:
                result['valid'] = False
                result['errors'].append("Missing 'question' or 'response' fields")

        elif dataset_format == 'instruction':
            if 'instruction' not in first_item or 'output' not in first_item:
                result['valid'] = False
                result['errors'].append("Missing 'instruction' or 'output' fields")

        # Check for empty examples
        empty_count = 0
        for i, item in enumerate(dataset):
            if dataset_format == 'qa':
                if not item.get('question') or not item.get('response'):
                    empty_count += 1
            elif dataset_format == 'instruction':
                if not item.get('instruction') or not item.get('output'):
                    empty_count += 1

        if empty_count > 0:
            result['warnings'].append(
                f"Found {empty_count} examples with empty fields"
            )

        # Size warnings
        if len(dataset) < 10:
            result['warnings'].append("Dataset is very small (< 10 examples)")
        elif len(dataset) < 50:
            result['warnings'].append("Dataset is small (< 50 examples)")

        return result

    def format_for_training(
        self,
        dataset: Dataset,
        task: str,
        system_prompt: Optional[str] = None
    ) -> Dataset:
        """
        Format dataset for training with chat template.

        Args:
            dataset: Raw dataset
            task: Task name
            system_prompt: Custom system prompt (uses task default if None)

        Returns:
            Formatted dataset with 'text' field
        """
        task_config = self.get_task_config(task)
        dataset_format = self.detect_format(dataset)

        if system_prompt is None:
            system_prompt = task_config.get('system_prompt', 'You are a helpful coding assistant.')

        # Get chat template tokens
        chat_config = self.tasks_config.get('chat_template', {})

        def format_qa(examples):
            """Format Q&A examples."""
            texts = []
            for question, response in zip(
                examples.get("question", []),
                examples.get("response", [])
            ):
                text = f"""<|im_start|>system
{system_prompt}<|im_end|>
<|im_start|>user
{question}<|im_end|>
<|im_start|>assistant
{response}<|im_end|>"""
                texts.append(text)
            return {"text": texts}

        def format_instruction(examples):
            """Format instruction examples."""
            texts = []
            for instruction, input_text, output in zip(
                examples.get("instruction", [""]*len(examples.get("output", []))),
                examples.get("input", [""]*len(examples.get("output", []))),
                examples.get("output", [""])
            ):
                if input_text:
                    text = f"""<|im_start|>system
{system_prompt}<|im_end|>
<|im_start|>user
{instruction}

{input_text}<|im_end|>
<|im_start|>assistant
{output}<|im_end|>"""
                else:
                    text = f"""<|im_start|>system
{system_prompt}<|im_end|>
<|im_start|>user
{instruction}<|im_end|>
<|im_start|>assistant
{output}<|im_end|>"""
                texts.append(text)
            return {"text": texts}

        # Apply formatting
        print(f"Formatting dataset as '{dataset_format}' for task '{task}'")

        if dataset_format == 'qa':
            formatted = dataset.map(
                format_qa,
                batched=True,
                remove_columns=dataset.column_names
            )
        elif dataset_format == 'instruction':
            formatted = dataset.map(
                format_instruction,
                batched=True,
                remove_columns=dataset.column_names
            )
        else:
            raise ValueError(f"Unknown dataset format: {dataset_format}")

        print("Dataset formatted successfully!")
        print(f"Sample formatted text:\n{formatted[0]['text'][:500]}...\n")

        return formatted

    def get_dataset_info(self, filepath: str) -> Dict[str, Any]:
        """
        Get information about a dataset without loading it fully.

        Args:
            filepath: Path to dataset file

        Returns:
            Dataset information dictionary
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Dataset file not found: {filepath}")

        with open(filepath, 'r') as f:
            data = json.load(f)

        info = {
            'path': str(filepath),
            'size': len(data) if isinstance(data, list) else 0,
            'format': 'unknown'
        }

        if isinstance(data, list) and len(data) > 0:
            first_item = data[0]
            if 'question' in first_item and 'response' in first_item:
                info['format'] = 'qa'
            elif 'instruction' in first_item and 'output' in first_item:
                info['format'] = 'instruction'

        return info


# Example usage
if __name__ == "__main__":
    manager = DatasetManager()

    # List available datasets
    print("Available datasets:")
    for dataset_file in manager.list_datasets():
        print(f"  - {dataset_file}")

    # Load and validate a dataset
    # dataset = manager.load_dataset('atlas_search_index', 'combined_training_data_10k.json')
    # validation = manager.validate_dataset(dataset, 'atlas_search_index')
    # print(f"\nValidation result: {validation}")
