#!/usr/bin/env python3
"""
Configuration loader for YAML-based configs.

Provides centralized access to all configuration files.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigLoader:
    """Load and manage configuration files."""

    def __init__(self, config_dir: str = "config"):
        """
        Initialize config loader.

        Args:
            config_dir: Path to configuration directory
        """
        self.config_dir = Path(config_dir)
        if not self.config_dir.exists():
            raise FileNotFoundError(f"Config directory not found: {config_dir}")

        self._cache = {}

    def load(self, config_name: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Load a configuration file.

        Args:
            config_name: Name of config file (without .yaml extension)
            use_cache: Whether to use cached config if available

        Returns:
            Parsed configuration dictionary
        """
        if use_cache and config_name in self._cache:
            return self._cache[config_name]

        config_path = self.config_dir / f"{config_name}.yaml"
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)

        if use_cache:
            self._cache[config_name] = config

        return config

    def get(self, config_name: str, key_path: str, default: Any = None) -> Any:
        """
        Get a specific value from config using dot notation.

        Args:
            config_name: Name of config file
            key_path: Dot-separated path to value (e.g., 'training.batch_size')
            default: Default value if key not found

        Returns:
            Configuration value

        Example:
            >>> loader = ConfigLoader()
            >>> batch_size = loader.get('training_profiles', 'profiles.standard.batch_size')
        """
        config = self.load(config_name)

        keys = key_path.split('.')
        value = config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def load_models(self) -> Dict[str, Any]:
        """Load models configuration."""
        return self.load('models')

    def load_tasks(self) -> Dict[str, Any]:
        """Load tasks configuration."""
        return self.load('tasks')

    def load_training_profiles(self) -> Dict[str, Any]:
        """Load training profiles configuration."""
        return self.load('training_profiles')

    def load_evaluation(self) -> Dict[str, Any]:
        """Load evaluation configuration."""
        return self.load('evaluation')

    def list_configs(self) -> list:
        """List all available configuration files."""
        return [f.stem for f in self.config_dir.glob('*.yaml')]

    def reload(self, config_name: Optional[str] = None):
        """
        Reload configuration from disk.

        Args:
            config_name: Specific config to reload, or None to reload all
        """
        if config_name:
            if config_name in self._cache:
                del self._cache[config_name]
        else:
            self._cache.clear()

    def validate_task(self, task_name: str) -> bool:
        """
        Validate that a task exists in configuration.

        Args:
            task_name: Name of the task

        Returns:
            True if task exists
        """
        tasks = self.load_tasks()
        return task_name in tasks.get('tasks', {})

    def validate_model(self, model_name: str) -> bool:
        """
        Validate that a model exists in configuration.

        Args:
            model_name: Name of the model

        Returns:
            True if model exists
        """
        models = self.load_models()
        return model_name in models.get('models', {})

    def validate_profile(self, profile_name: str) -> bool:
        """
        Validate that a training profile exists.

        Args:
            profile_name: Name of the profile

        Returns:
            True if profile exists
        """
        profiles = self.load_training_profiles()
        return profile_name in profiles.get('profiles', {})


# Example usage
if __name__ == "__main__":
    loader = ConfigLoader()

    print("Available configs:", loader.list_configs())
    print()

    # Load models
    models = loader.load_models()
    print("Available models:")
    for model_name in models['models'].keys():
        print(f"  - {model_name}")
    print()

    # Load tasks
    tasks = loader.load_tasks()
    print("Available tasks:")
    for task_name in tasks['tasks'].keys():
        print(f"  - {task_name}")
    print()

    # Get specific value
    batch_size = loader.get('training_profiles', 'profiles.standard.batch_size')
    print(f"Standard profile batch size: {batch_size}")
