#!/usr/bin/env python3
"""
IR Benchmark Loaders

Load and parse standard Information Retrieval benchmark datasets:
- MSLR-WEB30K, MSLR-WEB10K (Microsoft Learning to Rank)
- MQ2007, MQ2008 (Million Query Track)
- LETOR datasets (Learning to Rank)
- Robust04 (TREC)
"""

import os
import gzip
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from collections import defaultdict


class IRBenchmarkLoader:
    """Base class for loading IR benchmark datasets."""

    def __init__(self, data_dir: str):
        """
        Initialize benchmark loader.

        Args:
            data_dir: Directory containing benchmark data files
        """
        self.data_dir = Path(data_dir)
        self.queries = {}  # query_id -> query text
        self.documents = {}  # doc_id -> document text/features
        self.qrels = defaultdict(dict)  # query_id -> {doc_id -> relevance}

    def load(self):
        """Load all benchmark data. Override in subclasses."""
        raise NotImplementedError("Subclasses must implement load()")

    def get_query(self, query_id: str) -> Optional[str]:
        """Get query text by ID."""
        return self.queries.get(query_id)

    def get_document(self, doc_id: str) -> Optional[Any]:
        """Get document by ID."""
        return self.documents.get(doc_id)

    def get_relevance_scores(self, query_id: str) -> Dict[str, float]:
        """Get relevance scores for all documents for a query."""
        return self.qrels.get(query_id, {})

    def get_all_queries(self) -> Dict[str, str]:
        """Get all queries."""
        return self.queries

    def get_query_ids(self) -> List[str]:
        """Get list of all query IDs."""
        return list(self.queries.keys())


class MSLRLoader(IRBenchmarkLoader):
    """
    Loader for Microsoft Learning to Rank datasets (MSLR-WEB30K, MSLR-WEB10K).

    File format (LibSVM):
    <relevance> qid:<query_id> <feature_id>:<value> ... # <doc_id>
    """

    def __init__(self, data_dir: str, fold: str = "train"):
        """
        Initialize MSLR loader.

        Args:
            data_dir: Directory containing MSLR data
            fold: Which fold to load ('train', 'vali', 'test')
        """
        super().__init__(data_dir)
        self.fold = fold

    def load(self):
        """Load MSLR dataset."""
        fold_file = self.data_dir / f"{self.fold}.txt"

        if not fold_file.exists():
            # Try gzipped version
            fold_file = self.data_dir / f"{self.fold}.txt.gz"

        if not fold_file.exists():
            raise FileNotFoundError(f"MSLR data file not found: {fold_file}")

        print(f"Loading MSLR data from {fold_file}...")

        open_func = gzip.open if str(fold_file).endswith('.gz') else open
        mode = 'rt' if str(fold_file).endswith('.gz') else 'r'

        with open_func(fold_file, mode) as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                try:
                    self._parse_line(line)
                except Exception as e:
                    print(f"Warning: Error parsing line {line_num}: {e}")

        print(f"Loaded {len(self.queries)} queries, {len(self.qrels)} query-document pairs")

    def _parse_line(self, line: str):
        """Parse a single line in LibSVM format."""
        # Format: <relevance> qid:<qid> <fid>:<val> ... # <doc_id>
        parts = line.split('#')
        features_part = parts[0].strip()
        doc_id = parts[1].strip() if len(parts) > 1 else None

        tokens = features_part.split()
        if len(tokens) < 2:
            return

        relevance = float(tokens[0])

        # Extract query ID
        qid_token = tokens[1]
        if not qid_token.startswith('qid:'):
            return

        query_id = qid_token.split(':')[1]

        # Parse features
        features = {}
        for token in tokens[2:]:
            if ':' in token:
                fid, val = token.split(':')
                features[int(fid)] = float(val)

        # Generate doc_id if not provided
        if doc_id is None:
            doc_id = f"q{query_id}_d{len(self.qrels[query_id])}"

        # Store data
        if query_id not in self.queries:
            self.queries[query_id] = f"Query {query_id}"  # Placeholder

        self.documents[doc_id] = features
        self.qrels[query_id][doc_id] = relevance


class LetorLoader(IRBenchmarkLoader):
    """
    Loader for LETOR datasets (MQ2007, MQ2008, etc.).

    Similar format to MSLR but may have different feature sets.
    """

    def __init__(self, data_dir: str, fold: str = "train"):
        """
        Initialize LETOR loader.

        Args:
            data_dir: Directory containing LETOR data
            fold: Which fold to load ('train', 'vali', 'test')
        """
        super().__init__(data_dir)
        self.fold = fold

    def load(self):
        """Load LETOR dataset."""
        # Try different naming conventions
        possible_files = [
            self.data_dir / f"{self.fold}.txt",
            self.data_dir / f"Fold1" / f"{self.fold}.txt",
            self.data_dir / f"{self.fold}.dat",
        ]

        fold_file = None
        for f in possible_files:
            if f.exists():
                fold_file = f
                break

        if fold_file is None:
            raise FileNotFoundError(f"LETOR data file not found in {self.data_dir}")

        print(f"Loading LETOR data from {fold_file}...")

        with open(fold_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                try:
                    self._parse_line(line)
                except Exception as e:
                    print(f"Warning: Error parsing line {line_num}: {e}")

        print(f"Loaded {len(self.queries)} queries, {len(self.qrels)} query-document pairs")

    def _parse_line(self, line: str):
        """Parse a single line (same format as MSLR)."""
        # Reuse MSLR parsing logic
        mslr_parser = MSLRLoader(self.data_dir)
        mslr_parser.queries = self.queries
        mslr_parser.documents = self.documents
        mslr_parser.qrels = self.qrels
        mslr_parser._parse_line(line)


class Robust04Loader(IRBenchmarkLoader):
    """
    Loader for Robust04 TREC dataset.

    Requires:
    - topics file (queries)
    - qrels file (relevance judgments)
    - documents (optional, for full-text search)
    """

    def __init__(
        self,
        data_dir: str,
        topics_file: str = "topics.robust04.txt",
        qrels_file: str = "qrels.robust04.txt"
    ):
        """
        Initialize Robust04 loader.

        Args:
            data_dir: Directory containing Robust04 data
            topics_file: Name of topics file
            qrels_file: Name of qrels file
        """
        super().__init__(data_dir)
        self.topics_file = topics_file
        self.qrels_file = qrels_file

    def load(self):
        """Load Robust04 dataset."""
        self._load_topics()
        self._load_qrels()

    def _load_topics(self):
        """Load query topics."""
        topics_path = self.data_dir / self.topics_file

        if not topics_path.exists():
            raise FileNotFoundError(f"Topics file not found: {topics_path}")

        print(f"Loading topics from {topics_path}...")

        with open(topics_path, 'r') as f:
            current_num = None
            current_title = None

            for line in f:
                line = line.strip()

                if line.startswith('<num>'):
                    # Extract number: <num> Number: 301
                    current_num = line.split(':')[-1].strip()
                elif line.startswith('<title>'):
                    # Extract title
                    current_title = line.replace('<title>', '').strip()
                elif line.startswith('</top>') and current_num and current_title:
                    self.queries[current_num] = current_title
                    current_num = None
                    current_title = None

        print(f"Loaded {len(self.queries)} topics")

    def _load_qrels(self):
        """Load relevance judgments."""
        qrels_path = self.data_dir / self.qrels_file

        if not qrels_path.exists():
            raise FileNotFoundError(f"Qrels file not found: {qrels_path}")

        print(f"Loading qrels from {qrels_path}...")

        with open(qrels_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                # Format: query_id 0 doc_id relevance
                parts = line.split()
                if len(parts) < 4:
                    continue

                query_id = parts[0]
                doc_id = parts[2]
                relevance = int(parts[3])

                # Only store if query exists in topics
                if query_id in self.queries:
                    self.qrels[query_id][doc_id] = float(relevance)

        print(f"Loaded relevance judgments for {len(self.qrels)} queries")


class BenchmarkLoaderFactory:
    """Factory for creating appropriate benchmark loaders."""

    @staticmethod
    def create_loader(
        benchmark_name: str,
        data_dir: str,
        **kwargs
    ) -> IRBenchmarkLoader:
        """
        Create appropriate loader for a benchmark.

        Args:
            benchmark_name: Name of benchmark (mslr-web10k, mslr-web30k, mq2007, mq2008, letor, robust04)
            data_dir: Directory containing benchmark data
            **kwargs: Additional arguments for specific loaders

        Returns:
            Appropriate benchmark loader instance
        """
        benchmark_name = benchmark_name.lower()

        if 'mslr' in benchmark_name:
            return MSLRLoader(data_dir, **kwargs)
        elif 'mq200' in benchmark_name or 'letor' in benchmark_name:
            return LetorLoader(data_dir, **kwargs)
        elif 'robust' in benchmark_name:
            return Robust04Loader(data_dir, **kwargs)
        else:
            raise ValueError(f"Unknown benchmark: {benchmark_name}")

    @staticmethod
    def list_available_benchmarks() -> List[str]:
        """List all supported benchmarks."""
        return [
            'mslr-web10k',
            'mslr-web30k',
            'mq2007',
            'mq2008',
            'letor',
            'robust04'
        ]
