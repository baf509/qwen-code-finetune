"""
Evaluation modules for model benchmarking and comparison.

Provides tools for:
- Running benchmarks on multiple models
- Comparing model performance
- Generating reports
- Tracking experiments
"""

from .benchmark_runner import BenchmarkRunner
from .model_comparator import ModelComparator
from .report_generator import ReportGenerator

__all__ = [
    'BenchmarkRunner',
    'ModelComparator',
    'ReportGenerator'
]
