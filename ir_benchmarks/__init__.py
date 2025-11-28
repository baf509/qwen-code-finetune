"""
IR Benchmarks Module

Comprehensive Information Retrieval benchmark evaluation for Atlas Search queries.

Supports standard IR benchmarks:
- MSLR-WEB30K, MSLR-WEB10K
- MQ2007, MQ2008
- LETOR datasets
- Robust04

Key Components:
- RelevanceMetrics: NDCG, MAP, MRR, P@K, R@K, F1@K
- BenchmarkLoader: Load IR benchmark datasets
- AtlasSearchExecutor: Execute queries and collect scores
- IREvaluationPipeline: End-to-end evaluation workflow
"""

from .relevance_metrics import RelevanceMetrics
from .benchmark_loader import (
    IRBenchmarkLoader,
    MSLRLoader,
    LetorLoader,
    Robust04Loader,
    BenchmarkLoaderFactory
)
from .atlas_search_executor import AtlasSearchExecutor, QueryGenerator
from .ir_evaluation_pipeline import IREvaluationPipeline, ModelComparator

__all__ = [
    'RelevanceMetrics',
    'IRBenchmarkLoader',
    'MSLRLoader',
    'LetorLoader',
    'Robust04Loader',
    'BenchmarkLoaderFactory',
    'AtlasSearchExecutor',
    'QueryGenerator',
    'IREvaluationPipeline',
    'ModelComparator'
]

__version__ = '1.0.0'
