#!/usr/bin/env python3
"""
Relevance Metrics for Information Retrieval Evaluation

Implements standard IR metrics for evaluating search quality:
- NDCG (Normalized Discounted Cumulative Gain)
- MAP (Mean Average Precision)
- MRR (Mean Reciprocal Rank)
- Precision@K
- Recall@K
- F1@K
"""

import math
from typing import List, Dict, Any, Tuple
import numpy as np


class RelevanceMetrics:
    """Calculate Information Retrieval metrics based on relevance scores."""

    @staticmethod
    def dcg_at_k(relevance_scores: List[float], k: int = None) -> float:
        """
        Calculate Discounted Cumulative Gain at K.

        Args:
            relevance_scores: List of relevance scores in ranked order
            k: Cutoff position (None = use all)

        Returns:
            DCG@K score
        """
        if k is None:
            k = len(relevance_scores)

        relevance_scores = relevance_scores[:k]
        if not relevance_scores:
            return 0.0

        # DCG = sum(rel_i / log2(i + 1)) for i from 1 to k
        dcg = relevance_scores[0]
        for i in range(1, len(relevance_scores)):
            dcg += relevance_scores[i] / math.log2(i + 2)

        return dcg

    @staticmethod
    def ndcg_at_k(
        predicted_relevance: List[float],
        true_relevance: List[float],
        k: int = None
    ) -> float:
        """
        Calculate Normalized Discounted Cumulative Gain at K.

        Args:
            predicted_relevance: Relevance scores in predicted ranking order
            true_relevance: True relevance scores
            k: Cutoff position (None = use all)

        Returns:
            NDCG@K score (0.0 to 1.0)
        """
        if k is None:
            k = min(len(predicted_relevance), len(true_relevance))

        dcg = RelevanceMetrics.dcg_at_k(predicted_relevance, k)

        # Calculate ideal DCG (sort by true relevance descending)
        ideal_relevance = sorted(true_relevance, reverse=True)
        idcg = RelevanceMetrics.dcg_at_k(ideal_relevance, k)

        if idcg == 0.0:
            return 0.0

        return dcg / idcg

    @staticmethod
    def average_precision(
        predicted_ids: List[str],
        relevant_ids: List[str]
    ) -> float:
        """
        Calculate Average Precision.

        Args:
            predicted_ids: Document IDs in predicted ranking order
            relevant_ids: Set of relevant document IDs

        Returns:
            Average Precision score
        """
        if not relevant_ids:
            return 0.0

        relevant_set = set(relevant_ids)
        hits = 0
        sum_precisions = 0.0

        for i, doc_id in enumerate(predicted_ids):
            if doc_id in relevant_set:
                hits += 1
                precision_at_i = hits / (i + 1)
                sum_precisions += precision_at_i

        if hits == 0:
            return 0.0

        return sum_precisions / len(relevant_set)

    @staticmethod
    def mean_average_precision(
        predictions: List[List[str]],
        ground_truth: List[List[str]]
    ) -> float:
        """
        Calculate Mean Average Precision (MAP) across multiple queries.

        Args:
            predictions: List of ranked document ID lists (one per query)
            ground_truth: List of relevant document ID lists (one per query)

        Returns:
            MAP score
        """
        if not predictions or len(predictions) != len(ground_truth):
            return 0.0

        aps = []
        for pred, truth in zip(predictions, ground_truth):
            ap = RelevanceMetrics.average_precision(pred, truth)
            aps.append(ap)

        return sum(aps) / len(aps) if aps else 0.0

    @staticmethod
    def reciprocal_rank(predicted_ids: List[str], relevant_ids: List[str]) -> float:
        """
        Calculate Reciprocal Rank (RR).

        Args:
            predicted_ids: Document IDs in predicted ranking order
            relevant_ids: Set of relevant document IDs

        Returns:
            Reciprocal Rank (1/rank of first relevant document, or 0)
        """
        relevant_set = set(relevant_ids)

        for i, doc_id in enumerate(predicted_ids):
            if doc_id in relevant_set:
                return 1.0 / (i + 1)

        return 0.0

    @staticmethod
    def mean_reciprocal_rank(
        predictions: List[List[str]],
        ground_truth: List[List[str]]
    ) -> float:
        """
        Calculate Mean Reciprocal Rank (MRR) across multiple queries.

        Args:
            predictions: List of ranked document ID lists (one per query)
            ground_truth: List of relevant document ID lists (one per query)

        Returns:
            MRR score
        """
        if not predictions or len(predictions) != len(ground_truth):
            return 0.0

        rrs = []
        for pred, truth in zip(predictions, ground_truth):
            rr = RelevanceMetrics.reciprocal_rank(pred, truth)
            rrs.append(rr)

        return sum(rrs) / len(rrs) if rrs else 0.0

    @staticmethod
    def precision_at_k(
        predicted_ids: List[str],
        relevant_ids: List[str],
        k: int
    ) -> float:
        """
        Calculate Precision@K.

        Args:
            predicted_ids: Document IDs in predicted ranking order
            relevant_ids: Set of relevant document IDs
            k: Cutoff position

        Returns:
            Precision@K score
        """
        if k <= 0:
            return 0.0

        predicted_at_k = predicted_ids[:k]
        relevant_set = set(relevant_ids)

        hits = sum(1 for doc_id in predicted_at_k if doc_id in relevant_set)
        return hits / k

    @staticmethod
    def recall_at_k(
        predicted_ids: List[str],
        relevant_ids: List[str],
        k: int
    ) -> float:
        """
        Calculate Recall@K.

        Args:
            predicted_ids: Document IDs in predicted ranking order
            relevant_ids: Set of relevant document IDs
            k: Cutoff position

        Returns:
            Recall@K score
        """
        if not relevant_ids:
            return 0.0

        predicted_at_k = predicted_ids[:k]
        relevant_set = set(relevant_ids)

        hits = sum(1 for doc_id in predicted_at_k if doc_id in relevant_set)
        return hits / len(relevant_set)

    @staticmethod
    def f1_at_k(
        predicted_ids: List[str],
        relevant_ids: List[str],
        k: int
    ) -> float:
        """
        Calculate F1@K.

        Args:
            predicted_ids: Document IDs in predicted ranking order
            relevant_ids: Set of relevant document IDs
            k: Cutoff position

        Returns:
            F1@K score
        """
        precision = RelevanceMetrics.precision_at_k(predicted_ids, relevant_ids, k)
        recall = RelevanceMetrics.recall_at_k(predicted_ids, relevant_ids, k)

        if precision + recall == 0:
            return 0.0

        return 2 * (precision * recall) / (precision + recall)

    @staticmethod
    def evaluate_ranking(
        predicted_ranking: List[Tuple[str, float]],
        ground_truth: Dict[str, float],
        k_values: List[int] = None
    ) -> Dict[str, float]:
        """
        Comprehensive evaluation of a ranking.

        Args:
            predicted_ranking: List of (doc_id, score) tuples in ranked order
            ground_truth: Dict mapping doc_id to relevance score
            k_values: List of K values for @K metrics (default: [5, 10, 20])

        Returns:
            Dictionary of metric scores
        """
        if k_values is None:
            k_values = [5, 10, 20]

        # Extract predicted IDs and scores
        predicted_ids = [doc_id for doc_id, _ in predicted_ranking]
        predicted_scores = [score for _, score in predicted_ranking]

        # Get true relevance scores in predicted order
        true_relevance = [ground_truth.get(doc_id, 0.0) for doc_id in predicted_ids]

        # Get relevant documents (those with positive relevance)
        relevant_ids = [doc_id for doc_id, rel in ground_truth.items() if rel > 0]

        metrics = {}

        # NDCG@K
        for k in k_values:
            ndcg = RelevanceMetrics.ndcg_at_k(true_relevance, list(ground_truth.values()), k)
            metrics[f'ndcg@{k}'] = ndcg

        # Precision@K, Recall@K, F1@K
        for k in k_values:
            metrics[f'precision@{k}'] = RelevanceMetrics.precision_at_k(
                predicted_ids, relevant_ids, k
            )
            metrics[f'recall@{k}'] = RelevanceMetrics.recall_at_k(
                predicted_ids, relevant_ids, k
            )
            metrics[f'f1@{k}'] = RelevanceMetrics.f1_at_k(
                predicted_ids, relevant_ids, k
            )

        # AP and MRR
        metrics['average_precision'] = RelevanceMetrics.average_precision(
            predicted_ids, relevant_ids
        )
        metrics['reciprocal_rank'] = RelevanceMetrics.reciprocal_rank(
            predicted_ids, relevant_ids
        )

        return metrics

    @staticmethod
    def evaluate_multiple_queries(
        predictions: List[List[Tuple[str, float]]],
        ground_truths: List[Dict[str, float]],
        k_values: List[int] = None
    ) -> Dict[str, float]:
        """
        Evaluate multiple queries and aggregate results.

        Args:
            predictions: List of predicted rankings (one per query)
            ground_truths: List of ground truth relevance dicts (one per query)
            k_values: List of K values for @K metrics

        Returns:
            Dictionary of aggregated metric scores
        """
        if k_values is None:
            k_values = [5, 10, 20]

        if not predictions or len(predictions) != len(ground_truths):
            return {}

        # Evaluate each query
        all_metrics = []
        for pred, truth in zip(predictions, ground_truths):
            metrics = RelevanceMetrics.evaluate_ranking(pred, truth, k_values)
            all_metrics.append(metrics)

        # Aggregate metrics (mean across queries)
        aggregated = {}
        metric_names = all_metrics[0].keys()

        for metric_name in metric_names:
            values = [m[metric_name] for m in all_metrics]
            aggregated[metric_name] = sum(values) / len(values)
            aggregated[f'{metric_name}_std'] = float(np.std(values))

        # Add overall MAP and MRR
        predicted_ids_list = [
            [doc_id for doc_id, _ in pred] for pred in predictions
        ]
        relevant_ids_list = [
            [doc_id for doc_id, rel in truth.items() if rel > 0]
            for truth in ground_truths
        ]

        aggregated['MAP'] = RelevanceMetrics.mean_average_precision(
            predicted_ids_list, relevant_ids_list
        )
        aggregated['MRR'] = RelevanceMetrics.mean_reciprocal_rank(
            predicted_ids_list, relevant_ids_list
        )

        return aggregated
