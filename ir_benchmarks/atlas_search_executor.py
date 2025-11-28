#!/usr/bin/env python3
"""
Atlas Search Query Executor

Executes Atlas Search queries against MongoDB Atlas and collects relevance scores.
"""

import json
from typing import List, Dict, Any, Tuple

from pymongo import MongoClient
from pymongo.errors import PyMongoError


class AtlasSearchExecutor:
    """Execute Atlas Search queries and retrieve ranked results with scores."""

    def __init__(
        self,
        connection_string: str,
        database_name: str = "ir_benchmark_db",
        collection_name: str = "documents"
    ):
        """
        Initialize Atlas Search executor.

        Args:
            connection_string: MongoDB Atlas connection string (required)
            database_name: Name of database
            collection_name: Name of collection

        Raises:
            ValueError: If connection_string is not provided
            PyMongoError: If connection to MongoDB Atlas fails
        """
        if not connection_string:
            raise ValueError("connection_string is required for Atlas Search execution")

        self.database_name = database_name
        self.collection_name = collection_name
        self.client = None
        self.collection = None

        try:
            self.client = MongoClient(connection_string)
            # Test connection
            self.client.admin.command('ping')
            self.db = self.client[database_name]
            self.collection = self.db[collection_name]
            print(f"✅ Connected to MongoDB Atlas: {database_name}.{collection_name}")
        except PyMongoError as e:
            raise PyMongoError(f"Failed to connect to MongoDB Atlas: {e}")

    def execute_query(
        self,
        query: Dict[str, Any],
        limit: int = 100
    ) -> List[Tuple[str, float]]:
        """
        Execute an Atlas Search query and return ranked results with scores.

        Args:
            query: Atlas Search query (e.g., {'$search': {...}})
            limit: Maximum number of results to return

        Returns:
            List of (document_id, relevance_score) tuples in ranked order

        Raises:
            PyMongoError: If query execution fails
        """
        try:
            # Build aggregation pipeline
            pipeline = []

            # Add search stage
            if '$search' in query:
                pipeline.append(query)
            else:
                # Assume the query is the search stage content
                pipeline.append({'$search': query})

            # Add metadata projection to get search score
            pipeline.append({
                '$project': {
                    '_id': 1,
                    'doc_id': 1,
                    'score': {'$meta': 'searchScore'}
                }
            })

            # Limit results
            pipeline.append({'$limit': limit})

            # Execute aggregation
            results = list(self.collection.aggregate(pipeline))

            # Extract doc_id and score
            ranked_results = [
                (str(doc.get('doc_id', doc['_id'])), doc.get('score', 0.0))
                for doc in results
            ]

            return ranked_results

        except PyMongoError as e:
            raise PyMongoError(f"Error executing query: {e}")

    def batch_execute_queries(
        self,
        queries: List[Tuple[str, Dict[str, Any]]],
        limit: int = 100
    ) -> Dict[str, List[Tuple[str, float]]]:
        """
        Execute multiple queries in batch.

        Args:
            queries: List of (query_id, query) tuples
            limit: Maximum results per query

        Returns:
            Dict mapping query_id to ranked results
        """
        results = {}

        for query_id, query in queries:
            print(f"Executing query {query_id}...")
            ranked_results = self.execute_query(query, limit)
            results[query_id] = ranked_results

        return results

    def check_data_loaded(self) -> bool:
        """
        Check if benchmark data is already loaded in MongoDB.

        Returns:
            True if data exists, False otherwise
        """
        try:
            count = self.collection.count_documents({})
            return count > 0
        except PyMongoError:
            return False

    def index_documents(
        self,
        documents: List[Dict[str, Any]],
        index_definition: Dict[str, Any] = None,
        batch_size: int = 1000
    ) -> bool:
        """
        Index documents into MongoDB Atlas for search.

        Args:
            documents: List of documents to index
            index_definition: Atlas Search index definition (optional)
            batch_size: Number of documents to insert per batch

        Returns:
            True if successful

        Raises:
            PyMongoError: If document insertion fails
        """
        try:
            if not documents:
                print("No documents to index")
                return True

            # Insert documents in batches
            total = len(documents)
            print(f"Indexing {total:,} documents in batches of {batch_size}...")

            for i in range(0, total, batch_size):
                batch = documents[i:i + batch_size]
                self.collection.insert_many(batch, ordered=False)
                print(f"  Indexed {min(i + batch_size, total):,}/{total:,} documents")

            print(f"✅ Successfully indexed {total:,} documents")

            # Print index definition if provided
            if index_definition:
                print("\nAtlas Search index definition:")
                print(json.dumps(index_definition, indent=2))
                print("\nNote: Create this index via Atlas UI or mongocli")

            return True

        except PyMongoError as e:
            raise PyMongoError(f"Error indexing documents: {e}")

    def convert_ir_benchmark_to_documents(
        self,
        benchmark_docs: Dict[str, Dict[int, float]],
        include_features: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Convert IR benchmark documents (with features) to MongoDB documents.

        Args:
            benchmark_docs: Dict mapping doc_id to feature dict
            include_features: Whether to include all features in document

        Returns:
            List of MongoDB documents
        """
        documents = []

        for doc_id, features in benchmark_docs.items():
            doc = {
                '_id': doc_id,
                'doc_id': doc_id
            }

            if include_features:
                # Store features as nested object
                doc['features'] = features

                # Create searchable text fields from key features
                # (this is a simplified approach - customize based on your needs)
                doc['content'] = f"Document {doc_id} with features"

                # Extract some common features for text representation
                if 1 in features:  # Often feature 1 is term frequency
                    doc['term_freq'] = features[1]
                if 2 in features:  # Often feature 2 is document length
                    doc['doc_length'] = features[2]

            documents.append(doc)

        return documents

    def close(self):
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            print("MongoDB connection closed")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


class QueryGenerator:
    """Generate Atlas Search queries from IR benchmark queries."""

    @staticmethod
    def generate_text_search_query(
        query_text: str,
        field: str = "content",
        fuzzy: bool = False
    ) -> Dict[str, Any]:
        """
        Generate a basic text search query.

        Args:
            query_text: Query text
            field: Field to search in
            fuzzy: Enable fuzzy matching

        Returns:
            Atlas Search query
        """
        query = {
            '$search': {
                'text': {
                    'query': query_text,
                    'path': field
                }
            }
        }

        if fuzzy:
            query['$search']['text']['fuzzy'] = {
                'maxEdits': 1
            }

        return query

    @staticmethod
    def generate_compound_query(
        query_text: str,
        must_filters: List[Dict[str, Any]] = None,
        should_filters: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a compound search query.

        Args:
            query_text: Main query text
            must_filters: List of must filters
            should_filters: List of should filters

        Returns:
            Atlas Search compound query
        """
        compound = {
            'must': [
                {
                    'text': {
                        'query': query_text,
                        'path': 'content'
                    }
                }
            ]
        }

        if must_filters:
            compound['must'].extend(must_filters)

        if should_filters:
            compound['should'] = should_filters

        return {'$search': {'compound': compound}}

    @staticmethod
    def generate_weighted_query(
        query_text: str,
        fields: List[Tuple[str, float]]
    ) -> Dict[str, Any]:
        """
        Generate a query with field-specific weights.

        Args:
            query_text: Query text
            fields: List of (field_name, weight) tuples

        Returns:
            Atlas Search compound query with weighted fields
        """
        should_clauses = []

        for field, weight in fields:
            should_clauses.append({
                'text': {
                    'query': query_text,
                    'path': field,
                    'score': {'boost': {'value': weight}}
                }
            })

        return {
            '$search': {
                'compound': {
                    'should': should_clauses
                }
            }
        }
