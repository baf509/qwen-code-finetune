#!/usr/bin/env python3
"""
IR Evaluation Pipeline

End-to-end pipeline for evaluating Atlas Search query quality using
standard Information Retrieval benchmarks.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime

from .benchmark_loader import BenchmarkLoaderFactory, IRBenchmarkLoader
from .atlas_search_executor import AtlasSearchExecutor, QueryGenerator
from .relevance_metrics import RelevanceMetrics


class IREvaluationPipeline:
    """
    Complete pipeline for IR benchmark evaluation.

    Workflow:
    1. Load IR benchmark (queries + relevance judgments)
    2. Generate Atlas Search queries from benchmark queries
    3. Execute queries and collect ranked results
    4. Evaluate rankings using standard IR metrics
    5. Generate comprehensive reports
    """

    def __init__(
        self,
        benchmark_name: str,
        benchmark_data_dir: str,
        connection_string: str,
        database_name: str = "ir_benchmark_db",
        collection_name: str = "documents",
        output_dir: str = "ir_evaluation_results"
    ):
        """
        Initialize IR evaluation pipeline.

        Args:
            benchmark_name: Name of benchmark (mslr-web10k, mq2007, robust04, etc.)
            benchmark_data_dir: Directory containing benchmark data files
            connection_string: MongoDB Atlas connection string (required)
            database_name: MongoDB database name
            collection_name: MongoDB collection name
            output_dir: Directory for output results

        Raises:
            ValueError: If connection_string is not provided
        """
        if not connection_string:
            raise ValueError("connection_string is required for IR evaluation")

        self.benchmark_name = benchmark_name
        self.benchmark_data_dir = benchmark_data_dir
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize components
        print(f"Initializing IR evaluation pipeline for {benchmark_name}...")

        self.benchmark_loader = BenchmarkLoaderFactory.create_loader(
            benchmark_name, benchmark_data_dir
        )

        self.executor = AtlasSearchExecutor(
            connection_string=connection_string,
            database_name=database_name,
            collection_name=collection_name
        )

        self.results = {}
        self.metrics = {}

    def load_benchmark(self, force_reload: bool = False, **kwargs):
        """
        Load benchmark data from files.

        Args:
            force_reload: If True, reload data even if already in MongoDB
            **kwargs: Additional arguments for benchmark loader

        Returns:
            self for method chaining
        """
        print(f"\nLoading {self.benchmark_name} benchmark from files...")
        self.benchmark_loader.load(**kwargs)

        # Check if data needs to be loaded into MongoDB
        if force_reload or not self.executor.check_data_loaded():
            self._load_data_to_mongodb()
        else:
            print(f"✅ Benchmark data already loaded in MongoDB")

        return self

    def _load_data_to_mongodb(self):
        """
        Load benchmark data into MongoDB Atlas for searching.

        This method converts benchmark documents with features into searchable
        MongoDB documents and indexes them.
        """
        print(f"\n📦 Loading benchmark data into MongoDB...")

        # Collect all unique documents from qrels
        all_doc_ids = set()
        for docs in self.benchmark_loader.qrels.values():
            all_doc_ids.update(docs.keys())

        print(f"Found {len(all_doc_ids):,} unique documents to index")

        # Convert to MongoDB documents
        # For MSLR/LETOR, we use features as document content
        documents = []
        for doc_id in all_doc_ids:
            doc = {
                '_id': doc_id,
                'doc_id': doc_id,
                'benchmark': self.benchmark_name,
                # Create searchable text from doc_id
                # In practice, you'd use actual document text if available
                'content': f"Document {doc_id}",
                'title': f"Doc {doc_id}"
            }
            documents.append(doc)

        # Index documents
        self.executor.index_documents(documents)

        # Generate simple search index definition
        index_definition = {
            "mappings": {
                "dynamic": True,
                "fields": {
                    "content": {
                        "type": "string",
                        "analyzer": "lucene.standard"
                    },
                    "title": {
                        "type": "string",
                        "analyzer": "lucene.standard"
                    }
                }
            }
        }

        print("\n💡 Recommended Atlas Search Index:")
        print(json.dumps(index_definition, indent=2))
        print("\nCreate this index in Atlas UI for best results")

        return self

    def generate_queries(
        self,
        query_generator_func = None,
        max_queries: int = None
    ) -> List[Tuple[str, Dict[str, Any]]]:
        """
        Generate Atlas Search queries from benchmark queries.

        Args:
            query_generator_func: Custom function to generate queries
                                 (query_id, query_text) -> atlas_search_query
            max_queries: Maximum number of queries to process (None = all)

        Returns:
            List of (query_id, atlas_search_query) tuples
        """
        print("\nGenerating Atlas Search queries...")

        all_queries = self.benchmark_loader.get_all_queries()
        query_ids = list(all_queries.keys())[:max_queries] if max_queries else list(all_queries.keys())

        generated_queries = []

        for query_id in query_ids:
            query_text = all_queries[query_id]

            if query_generator_func:
                # Use custom query generator
                atlas_query = query_generator_func(query_id, query_text)
            else:
                # Use default: simple text search
                atlas_query = QueryGenerator.generate_text_search_query(query_text)

            generated_queries.append((query_id, atlas_query))

        print(f"Generated {len(generated_queries)} queries")
        return generated_queries

    def execute_queries(
        self,
        queries: List[Tuple[str, Dict[str, Any]]],
        limit: int = 100
    ) -> Dict[str, List[Tuple[str, float]]]:
        """
        Execute generated queries and collect results.

        Args:
            queries: List of (query_id, atlas_search_query) tuples
            limit: Maximum results per query

        Returns:
            Dict mapping query_id to ranked results
        """
        print(f"\nExecuting {len(queries)} queries...")
        self.results = self.executor.batch_execute_queries(queries, limit)
        print(f"Completed execution for {len(self.results)} queries")
        return self.results

    def evaluate_results(
        self,
        k_values: List[int] = None
    ) -> Dict[str, float]:
        """
        Evaluate results using IR metrics.

        Args:
            k_values: List of K values for @K metrics (default: [5, 10, 20])

        Returns:
            Aggregated metrics across all queries
        """
        if k_values is None:
            k_values = [5, 10, 20]

        print(f"\nEvaluating results using IR metrics...")

        # Prepare data for evaluation
        predictions = []
        ground_truths = []

        for query_id, ranked_results in self.results.items():
            # Get ground truth relevance scores for this query
            true_relevance = self.benchmark_loader.get_relevance_scores(query_id)

            if not true_relevance:
                continue

            predictions.append(ranked_results)
            ground_truths.append(true_relevance)

        # Calculate metrics
        self.metrics = RelevanceMetrics.evaluate_multiple_queries(
            predictions, ground_truths, k_values
        )

        self._print_metrics()
        return self.metrics

    def _print_metrics(self):
        """Print evaluation metrics in a formatted way."""
        print("\n" + "="*80)
        print("EVALUATION METRICS")
        print("="*80)

        # Group metrics by type
        ndcg_metrics = {k: v for k, v in self.metrics.items() if k.startswith('ndcg@')}
        precision_metrics = {k: v for k, v in self.metrics.items() if k.startswith('precision@')}
        recall_metrics = {k: v for k, v in self.metrics.items() if k.startswith('recall@')}
        f1_metrics = {k: v for k, v in self.metrics.items() if k.startswith('f1@')}

        # Print NDCG
        print("\nNDCG (Normalized Discounted Cumulative Gain):")
        for metric, value in sorted(ndcg_metrics.items()):
            std = self.metrics.get(f'{metric}_std', 0.0)
            print(f"  {metric}: {value:.4f} (±{std:.4f})")

        # Print Precision, Recall, F1
        print("\nPrecision @ K:")
        for metric, value in sorted(precision_metrics.items()):
            k = metric.split('@')[1]
            rec = recall_metrics.get(f'recall@{k}', 0.0)
            f1 = f1_metrics.get(f'f1@{k}', 0.0)
            print(f"  P@{k}: {value:.4f}  |  R@{k}: {rec:.4f}  |  F1@{k}: {f1:.4f}")

        # Print MAP and MRR
        print("\nOverall Metrics:")
        print(f"  MAP (Mean Average Precision): {self.metrics.get('MAP', 0.0):.4f}")
        print(f"  MRR (Mean Reciprocal Rank):   {self.metrics.get('MRR', 0.0):.4f}")

        print("="*80)

    def save_results(self, filename: str = None):
        """
        Save evaluation results to JSON file.

        Args:
            filename: Output filename (default: auto-generated)
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.benchmark_name}_results_{timestamp}.json"

        output_file = self.output_dir / filename

        results_data = {
            'benchmark': self.benchmark_name,
            'timestamp': datetime.now().isoformat(),
            'num_queries': len(self.results),
            'metrics': self.metrics,
            'per_query_results': {
                query_id: {
                    'ranked_docs': [
                        {'doc_id': doc_id, 'score': score}
                        for doc_id, score in results
                    ]
                }
                for query_id, results in self.results.items()
            }
        }

        with open(output_file, 'w') as f:
            json.dump(results_data, f, indent=2)

        print(f"\n✅ Results saved to: {output_file}")
        return str(output_file)

    def run_full_pipeline(
        self,
        query_generator_func=None,
        max_queries: int = None,
        k_values: List[int] = None,
        save: bool = True
    ) -> Dict[str, float]:
        """
        Run complete evaluation pipeline.

        Args:
            query_generator_func: Custom query generator function
            max_queries: Maximum queries to evaluate
            k_values: K values for metrics
            save: Whether to save results

        Returns:
            Evaluation metrics
        """
        print(f"\n{'='*80}")
        print(f"Running IR Evaluation Pipeline: {self.benchmark_name}")
        print(f"{'='*80}")

        # Step 1: Load benchmark
        self.load_benchmark()

        # Step 2: Generate queries
        queries = self.generate_queries(query_generator_func, max_queries)

        # Step 3: Execute queries
        self.execute_queries(queries)

        # Step 4: Evaluate results
        metrics = self.evaluate_results(k_values)

        # Step 5: Save results
        if save:
            self.save_results()

        print(f"\n✅ Pipeline complete!")
        return metrics

    def close(self):
        """Clean up resources."""
        self.executor.close()


class ModelComparator:
    """Compare multiple models on IR benchmarks."""

    def __init__(self, output_dir: str = "ir_comparison_results"):
        """Initialize model comparator."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.model_results = {}

    def add_model_results(
        self,
        model_name: str,
        metrics: Dict[str, float]
    ):
        """
        Add results for a model.

        Args:
            model_name: Name of the model
            metrics: Evaluation metrics
        """
        self.model_results[model_name] = metrics

    def compare_models(self) -> Dict[str, Any]:
        """
        Compare all models and identify winner.

        Returns:
            Comparison results
        """
        if not self.model_results:
            return {}

        print("\n" + "="*80)
        print("MODEL COMPARISON")
        print("="*80)

        # Find best model for each metric
        key_metrics = ['MAP', 'MRR', 'ndcg@10', 'ndcg@20']

        comparison = {
            'models': {},
            'winners': {},
            'rankings': {}
        }

        for metric in key_metrics:
            scores = {}
            for model_name, metrics in self.model_results.items():
                score = metrics.get(metric, 0.0)
                scores[model_name] = score

            # Sort models by score
            sorted_models = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            comparison['rankings'][metric] = sorted_models
            comparison['winners'][metric] = sorted_models[0][0] if sorted_models else None

        # Print comparison
        print(f"\n{'Model':<30} {'MAP':<10} {'MRR':<10} {'NDCG@10':<10} {'NDCG@20':<10}")
        print("-" * 70)

        for model_name, metrics in self.model_results.items():
            map_score = metrics.get('MAP', 0.0)
            mrr_score = metrics.get('MRR', 0.0)
            ndcg10 = metrics.get('ndcg@10', 0.0)
            ndcg20 = metrics.get('ndcg@20', 0.0)

            print(f"{model_name:<30} {map_score:<10.4f} {mrr_score:<10.4f} {ndcg10:<10.4f} {ndcg20:<10.4f}")

        print("\n" + "="*80)
        print("WINNERS BY METRIC:")
        for metric, winner in comparison['winners'].items():
            score = self.model_results[winner].get(metric, 0.0)
            print(f"  {metric}: 🏆 {winner} ({score:.4f})")
        print("="*80)

        return comparison

    def save_comparison(self, filename: str = None):
        """Save comparison results."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"model_comparison_{timestamp}.json"

        output_file = self.output_dir / filename

        comparison_data = {
            'timestamp': datetime.now().isoformat(),
            'models': self.model_results,
            'comparison': self.compare_models()
        }

        with open(output_file, 'w') as f:
            json.dump(comparison_data, f, indent=2)

        print(f"\n✅ Comparison saved to: {output_file}")
        return str(output_file)
