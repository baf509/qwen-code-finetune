#!/usr/bin/env python3
"""
Model registry for centralized model management.

Handles model loading, configuration, and metadata.
"""

import os
import torch
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from unsloth import FastLanguageModel

from .config_loader import ConfigLoader


class ModelRegistry:
    """Central registry for all available models."""

    def __init__(self, config_loader: Optional[ConfigLoader] = None):
        """
        Initialize model registry.

        Args:
            config_loader: ConfigLoader instance (creates new if None)
        """
        self.config_loader = config_loader or ConfigLoader()
        self.models_config = self.config_loader.load_models()
        self._loaded_models = {}

    def list_models(self) -> list:
        """
        Get list of all available model names.

        Returns:
            List of model names
        """
        return list(self.models_config['models'].keys())

    def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """
        Get model configuration and metadata.

        Args:
            model_name: Name of the model

        Returns:
            Model information dictionary

        Raises:
            ValueError: If model not found
        """
        if model_name not in self.models_config['models']:
            available = ", ".join(self.list_models())
            raise ValueError(
                f"Model '{model_name}' not found. "
                f"Available models: {available}"
            )

        return self.models_config['models'][model_name]

    def get_hf_name(self, model_name: str) -> str:
        """
        Get HuggingFace model name.

        Args:
            model_name: Local model name

        Returns:
            HuggingFace model identifier
        """
        info = self.get_model_info(model_name)
        return info['hf_name']

    def get_lora_config(self) -> Dict[str, Any]:
        """
        Get default LoRA configuration.

        Returns:
            LoRA configuration dictionary
        """
        return self.models_config.get('lora', {})

    def load_model(
        self,
        model_name: str,
        max_seq_length: Optional[int] = None,
        dtype: Optional[Any] = None,
        load_in_4bit: bool = True,
        cache: bool = True
    ) -> Tuple[Any, Any]:
        """
        Load a model from HuggingFace.

        Args:
            model_name: Name of the model to load
            max_seq_length: Maximum sequence length (uses model default if None)
            dtype: Data type (auto-detect if None)
            load_in_4bit: Whether to use 4-bit quantization
            cache: Whether to cache loaded model

        Returns:
            Tuple of (model, tokenizer)

        Example:
            >>> registry = ModelRegistry()
            >>> model, tokenizer = registry.load_model('qwen2.5-coder-7b')
        """
        # Check cache
        cache_key = f"{model_name}_{max_seq_length}_{load_in_4bit}"
        if cache and cache_key in self._loaded_models:
            print(f"Using cached model: {model_name}")
            return self._loaded_models[cache_key]

        # Get model info
        model_info = self.get_model_info(model_name)
        hf_name = model_info['hf_name']

        # Use model's default context length if not specified
        if max_seq_length is None:
            max_seq_length = model_info.get('context_length', 2048)

        print(f"Loading model: {model_name}")
        print(f"  HuggingFace: {hf_name}")
        print(f"  Max sequence length: {max_seq_length}")
        print(f"  4-bit quantization: {load_in_4bit}")

        # Load model using Unsloth
        model, tokenizer = FastLanguageModel.from_pretrained(
            model_name=hf_name,
            max_seq_length=max_seq_length,
            dtype=dtype,
            load_in_4bit=load_in_4bit,
        )

        print("Model loaded successfully!")

        # Cache if requested
        if cache:
            self._loaded_models[cache_key] = (model, tokenizer)

        return model, tokenizer

    def load_fine_tuned_model(
        self,
        model_path: str,
        max_seq_length: Optional[int] = None,
        dtype: Optional[Any] = None,
        load_in_4bit: bool = True
    ) -> Tuple[Any, Any]:
        """
        Load a fine-tuned model from local path.

        Args:
            model_path: Path to fine-tuned model directory
            max_seq_length: Maximum sequence length
            dtype: Data type (auto-detect if None)
            load_in_4bit: Whether to use 4-bit quantization

        Returns:
            Tuple of (model, tokenizer)
        """
        model_path = Path(model_path)
        if not model_path.exists():
            raise FileNotFoundError(f"Model path not found: {model_path}")

        print(f"Loading fine-tuned model from: {model_path}")

        # Load model using Unsloth
        model, tokenizer = FastLanguageModel.from_pretrained(
            model_name=str(model_path),
            max_seq_length=max_seq_length or 2048,
            dtype=dtype,
            load_in_4bit=load_in_4bit,
        )

        print("Fine-tuned model loaded successfully!")
        return model, tokenizer

    def apply_lora(
        self,
        model: Any,
        r: Optional[int] = None,
        alpha: Optional[int] = None,
        dropout: Optional[float] = None,
        target_modules: Optional[list] = None
    ) -> Any:
        """
        Apply LoRA adapters to a model.

        Args:
            model: Base model
            r: LoRA rank (uses config default if None)
            alpha: LoRA alpha (uses config default if None)
            dropout: LoRA dropout (uses config default if None)
            target_modules: Modules to apply LoRA (uses config default if None)

        Returns:
            Model with LoRA adapters
        """
        lora_config = self.get_lora_config()

        r = r or lora_config.get('r', 16)
        alpha = alpha or lora_config.get('alpha', 16)
        dropout = dropout or lora_config.get('dropout', 0)
        target_modules = target_modules or lora_config.get('target_modules')

        print(f"Applying LoRA adapters:")
        print(f"  r={r}, alpha={alpha}, dropout={dropout}")
        print(f"  target_modules={target_modules}")

        model = FastLanguageModel.get_peft_model(
            model,
            r=r,
            target_modules=target_modules,
            lora_alpha=alpha,
            lora_dropout=dropout,
            bias="none",
            use_gradient_checkpointing="unsloth",
            random_state=3407,
            use_rslora=False,
            loftq_config=None,
        )

        print("LoRA adapters applied successfully!")
        return model

    def prepare_for_inference(self, model: Any) -> Any:
        """
        Prepare model for fast inference.

        Args:
            model: Model to prepare

        Returns:
            Optimized model
        """
        print("Preparing model for inference...")
        model = FastLanguageModel.for_inference(model)
        return model

    def clear_cache(self):
        """Clear loaded model cache."""
        self._loaded_models.clear()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def get_recommended_batch_size(self, model_name: str) -> int:
        """
        Get recommended batch size for a model.

        Args:
            model_name: Name of the model

        Returns:
            Recommended batch size
        """
        info = self.get_model_info(model_name)
        return info.get('recommended_batch_size', 2)

    def print_model_info(self, model_name: str):
        """
        Print detailed model information.

        Args:
            model_name: Name of the model
        """
        info = self.get_model_info(model_name)

        print(f"\n{'='*60}")
        print(f"Model: {model_name}")
        print(f"{'='*60}")
        print(f"HuggingFace: {info['hf_name']}")
        print(f"Type: {info['type']}")
        print(f"Parameters: {info['params']}")
        print(f"Context Length: {info['context_length']}")
        print(f"Description: {info['description']}")
        print(f"Recommended Batch Size: {info.get('recommended_batch_size', 'N/A')}")
        print(f"{'='*60}\n")


# Example usage
if __name__ == "__main__":
    registry = ModelRegistry()

    print("Available models:")
    for model_name in registry.list_models():
        registry.print_model_info(model_name)

    # Load a model
    # model, tokenizer = registry.load_model('qwen2.5-coder-7b')
