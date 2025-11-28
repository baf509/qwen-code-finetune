#!/usr/bin/env python3
"""
Base task class for all fine-tuning tasks.

Defines the interface that all tasks must implement.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import json


class BaseTask(ABC):
    """Abstract base class for all training tasks."""

    def __init__(self, task_name: str, task_config: Dict[str, Any]):
        """
        Initialize task.

        Args:
            task_name: Name of the task
            task_config: Task configuration from config/tasks.yaml
        """
        self.task_name = task_name
        self.config = task_config
        self.system_prompt = task_config.get('system_prompt', 'You are a helpful coding assistant.')

    @abstractmethod
    def validate_output(self, output: str) -> Dict[str, Any]:
        """
        Validate model output for this task.

        Args:
            output: Generated output from the model

        Returns:
            Dictionary with:
                - 'valid': bool indicating if output is valid
                - 'errors': list of error messages
                - 'warnings': list of warning messages
                - 'score': float 0-1 indicating quality
        """
        pass

    @abstractmethod
    def compute_metrics(
        self,
        predictions: List[str],
        ground_truth: List[str]
    ) -> Dict[str, float]:
        """
        Compute task-specific evaluation metrics.

        Args:
            predictions: List of model predictions
            ground_truth: List of ground truth outputs

        Returns:
            Dictionary of metric names to scores
        """
        pass

    def format_prompt(self, instruction: str, input_text: str = "") -> str:
        """
        Format a prompt for this task.

        Args:
            instruction: The instruction/question
            input_text: Optional additional context

        Returns:
            Formatted prompt string
        """
        if input_text:
            prompt = f"""<|im_start|>system
{self.system_prompt}<|im_end|>
<|im_start|>user
{instruction}

{input_text}<|im_end|>
<|im_start|>assistant
"""
        else:
            prompt = f"""<|im_start|>system
{self.system_prompt}<|im_end|>
<|im_start|>user
{instruction}<|im_end|>
<|im_start|>assistant
"""
        return prompt

    def extract_json(self, text: str) -> Optional[Dict]:
        """
        Extract JSON from model output.

        Handles code blocks and plain JSON.

        Args:
            text: Model output text

        Returns:
            Parsed JSON dictionary or None if invalid
        """
        # Remove markdown code blocks
        text = text.strip()

        # Try to find JSON in code blocks
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            if end != -1:
                text = text[start:end].strip()
        elif "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            if end != -1:
                text = text[start:end].strip()

        # Try to parse JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to find JSON-like content
            for line in text.split('\n'):
                line = line.strip()
                if line.startswith('{') or line.startswith('['):
                    try:
                        return json.loads(line)
                    except:
                        continue
            return None

    def is_valid_json(self, text: str) -> bool:
        """
        Check if output contains valid JSON.

        Args:
            text: Text to check

        Returns:
            True if valid JSON is found
        """
        return self.extract_json(text) is not None

    def get_evaluation_metrics(self) -> List[str]:
        """
        Get list of evaluation metrics for this task.

        Returns:
            List of metric names
        """
        return self.config.get('evaluation_metrics', [])

    def get_description(self) -> str:
        """Get task description."""
        return self.config.get('description', '')

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(task_name='{self.task_name}')>"
