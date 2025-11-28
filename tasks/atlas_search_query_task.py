#!/usr/bin/env python3
"""
Atlas Search Query Task Implementation

Validates and evaluates Atlas Search query generation with:
- Query syntax validation
- Operator validation ($search, compound, text, etc.)
- Query structure checking
- Nested query validation
"""

import json
import re
from typing import Dict, Any, List, Optional, Set
from .base_task import BaseTask


class AtlasSearchQueryTask(BaseTask):
    """Task for generating and validating Atlas Search queries."""

    # Valid $search operators
    VALID_SEARCH_OPERATORS = {
        'text', 'autocomplete', 'compound', 'equals', 'exists',
        'moreLikeThis', 'near', 'phrase', 'queryString', 'range',
        'regex', 'wildcard', 'geoShape', 'geoWithin', 'embeddedDocument',
        'span', 'in', 'facet', 'vectorSearch'
    }

    # Valid compound operators
    VALID_COMPOUND_CLAUSES = {'must', 'mustNot', 'should', 'filter'}

    # Required fields for operators
    REQUIRED_FIELDS = {
        'text': ['query', 'path'],
        'autocomplete': ['query', 'path'],
        'phrase': ['query', 'path'],
        'equals': ['value', 'path'],
        'range': ['path'],
        'regex': ['query', 'path'],
        'wildcard': ['query', 'path'],
        'near': ['origin', 'path'],
    }

    def __init__(self, task_name: str, task_config: Dict[str, Any]):
        """Initialize the Atlas Search Query task."""
        super().__init__(task_name, task_config)

    def validate_output(self, output: str) -> Dict[str, Any]:
        """
        Validate model output for Atlas Search query.

        Args:
            output: Model-generated query (JSON or text with JSON)

        Returns:
            Validation results with errors, warnings, and metrics
        """
        result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'metrics': {},
            'parsed_json': None
        }

        # Extract JSON from output
        parsed_json = self.extract_json(output)

        if parsed_json is None:
            result['valid'] = False
            result['errors'].append("No valid JSON found in output")
            return result

        result['parsed_json'] = parsed_json

        # Validate query structure
        self._validate_query_structure(parsed_json, result)

        # Compute metrics
        result['metrics']['has_search'] = '$search' in parsed_json
        result['metrics']['operator_count'] = self._count_operators(parsed_json)
        result['metrics']['has_compound'] = self._has_compound(parsed_json)
        result['metrics']['nesting_depth'] = self._calculate_nesting_depth(parsed_json)

        return result

    def _validate_query_structure(self, query: Dict[str, Any], result: Dict[str, Any]):
        """Validate basic query structure."""
        # Check for $search operator
        if '$search' not in query:
            result['warnings'].append("Query missing '$search' operator - may not be an Atlas Search query")
            return

        search_query = query['$search']

        # Validate search query is a dict
        if not isinstance(search_query, dict):
            result['errors'].append("$search must be an object")
            result['valid'] = False
            return

        # Validate operators in search query
        self._validate_search_operators(search_query, result)

    def _validate_search_operators(
        self,
        search_query: Dict[str, Any],
        result: Dict[str, Any],
        path: str = "$search"
    ):
        """Validate search operators recursively."""
        # Check if this is a compound query
        if 'compound' in search_query:
            self._validate_compound(search_query['compound'], result, path)
            return

        # Check for known operators
        found_operators = set(search_query.keys()) & self.VALID_SEARCH_OPERATORS

        if not found_operators:
            result['warnings'].append(
                f"No recognized search operator found at {path}. "
                f"Found keys: {list(search_query.keys())}"
            )
            return

        # Validate each operator
        for operator in found_operators:
            operator_def = search_query[operator]
            self._validate_operator(operator, operator_def, result, path)

    def _validate_compound(
        self,
        compound_def: Dict[str, Any],
        result: Dict[str, Any],
        path: str
    ):
        """Validate compound query structure."""
        if not isinstance(compound_def, dict):
            result['errors'].append(f"{path}.compound must be an object")
            result['valid'] = False
            return

        # Check for at least one valid clause
        found_clauses = set(compound_def.keys()) & self.VALID_COMPOUND_CLAUSES

        if not found_clauses:
            result['errors'].append(
                f"{path}.compound has no valid clauses (must, mustNot, should, filter)"
            )
            result['valid'] = False
            return

        # Validate each clause
        for clause in found_clauses:
            clause_value = compound_def[clause]

            if not isinstance(clause_value, list):
                result['errors'].append(f"{path}.compound.{clause} must be an array")
                result['valid'] = False
                continue

            # Validate operators in each clause item
            for i, operator_def in enumerate(clause_value):
                if isinstance(operator_def, dict):
                    self._validate_search_operators(
                        operator_def,
                        result,
                        f"{path}.compound.{clause}[{i}]"
                    )

    def _validate_operator(
        self,
        operator: str,
        operator_def: Any,
        result: Dict[str, Any],
        path: str
    ):
        """Validate a specific search operator."""
        if not isinstance(operator_def, dict):
            result['errors'].append(f"{path}.{operator} must be an object")
            result['valid'] = False
            return

        # Check required fields
        if operator in self.REQUIRED_FIELDS:
            required = self.REQUIRED_FIELDS[operator]
            missing = [f for f in required if f not in operator_def]

            if missing:
                result['errors'].append(
                    f"{path}.{operator} missing required fields: {missing}"
                )
                result['valid'] = False

        # Operator-specific validation
        if operator == 'text':
            self._validate_text_operator(operator_def, result, path)
        elif operator == 'range':
            self._validate_range_operator(operator_def, result, path)
        elif operator == 'near':
            self._validate_near_operator(operator_def, result, path)

    def _validate_text_operator(
        self,
        text_def: Dict[str, Any],
        result: Dict[str, Any],
        path: str
    ):
        """Validate text search operator."""
        # Validate query is present and is string or array
        if 'query' in text_def:
            query = text_def['query']
            if not isinstance(query, (str, list)):
                result['errors'].append(
                    f"{path}.text.query must be a string or array"
                )
                result['valid'] = False

        # Validate path
        if 'path' in text_def:
            path_val = text_def['path']
            if not isinstance(path_val, (str, list, dict)):
                result['errors'].append(
                    f"{path}.text.path must be a string, array, or object"
                )
                result['valid'] = False

        # Check for fuzzy
        if 'fuzzy' in text_def:
            fuzzy = text_def['fuzzy']
            if not isinstance(fuzzy, dict):
                result['warnings'].append(f"{path}.text.fuzzy should be an object")

    def _validate_range_operator(
        self,
        range_def: Dict[str, Any],
        result: Dict[str, Any],
        path: str
    ):
        """Validate range operator."""
        # Must have at least one of: gt, gte, lt, lte
        range_ops = {'gt', 'gte', 'lt', 'lte'}
        found = range_ops & set(range_def.keys())

        if not found:
            result['errors'].append(
                f"{path}.range must have at least one of: {range_ops}"
            )
            result['valid'] = False

    def _validate_near_operator(
        self,
        near_def: Dict[str, Any],
        result: Dict[str, Any],
        path: str
    ):
        """Validate near (proximity) operator."""
        if 'origin' in near_def:
            # Check that origin is a number or date
            origin = near_def['origin']
            if not isinstance(origin, (int, float, str)):
                result['warnings'].append(
                    f"{path}.near.origin should be a number or date"
                )

        if 'pivot' not in near_def:
            result['warnings'].append(
                f"{path}.near should include 'pivot' for distance decay"
            )

    def _count_operators(self, query: Dict[str, Any]) -> int:
        """Count total number of search operators in query."""
        if '$search' not in query:
            return 0

        return self._count_operators_recursive(query['$search'])

    def _count_operators_recursive(self, obj: Any) -> int:
        """Recursively count operators."""
        if not isinstance(obj, dict):
            return 0

        count = 0

        # Count recognized operators
        count += len(set(obj.keys()) & self.VALID_SEARCH_OPERATORS)

        # Recurse into compound clauses
        if 'compound' in obj and isinstance(obj['compound'], dict):
            for clause in self.VALID_COMPOUND_CLAUSES:
                if clause in obj['compound'] and isinstance(obj['compound'][clause], list):
                    for item in obj['compound'][clause]:
                        count += self._count_operators_recursive(item)

        return count

    def _has_compound(self, query: Dict[str, Any]) -> bool:
        """Check if query uses compound operator."""
        if '$search' not in query:
            return False

        return 'compound' in query['$search']

    def _calculate_nesting_depth(self, query: Dict[str, Any]) -> int:
        """Calculate maximum nesting depth of query."""
        if '$search' not in query:
            return 0

        return self._calculate_depth_recursive(query['$search'], 0)

    def _calculate_depth_recursive(self, obj: Any, current_depth: int) -> int:
        """Recursively calculate nesting depth."""
        if not isinstance(obj, dict):
            return current_depth

        max_depth = current_depth

        # Check compound clauses
        if 'compound' in obj and isinstance(obj['compound'], dict):
            for clause in self.VALID_COMPOUND_CLAUSES:
                if clause in obj['compound'] and isinstance(obj['compound'][clause], list):
                    for item in obj['compound'][clause]:
                        depth = self._calculate_depth_recursive(item, current_depth + 1)
                        max_depth = max(max_depth, depth)

        return max_depth

    def compute_metrics(
        self,
        predictions: List[str],
        ground_truth: List[str]
    ) -> Dict[str, float]:
        """
        Compute evaluation metrics for Atlas Search query generation.

        Args:
            predictions: List of model-generated queries
            ground_truth: List of correct queries

        Returns:
            Dictionary of metric scores
        """
        metrics = {
            'json_validity': 0.0,
            'structure_validity': 0.0,
            'operator_accuracy': 0.0,
            'syntax_correctness': 0.0
        }

        if not predictions:
            return metrics

        valid_json_count = 0
        valid_structure_count = 0
        total_operator_matches = 0
        total_operators = 0

        for pred, truth in zip(predictions, ground_truth):
            # Validate prediction
            pred_result = self.validate_output(pred)
            truth_json = self.extract_json(truth)

            # JSON validity
            if pred_result['parsed_json'] is not None:
                valid_json_count += 1

            # Structure validity
            if pred_result['valid']:
                valid_structure_count += 1

            # Compare operators if both are valid
            if pred_result['parsed_json'] and truth_json:
                pred_ops = self._extract_operators(pred_result['parsed_json'])
                truth_ops = self._extract_operators(truth_json)

                if truth_ops:
                    matches = len(pred_ops & truth_ops)
                    total_operator_matches += matches
                    total_operators += len(truth_ops)

        # Calculate metrics
        n = len(predictions)
        metrics['json_validity'] = valid_json_count / n
        metrics['structure_validity'] = valid_structure_count / n
        metrics['operator_accuracy'] = total_operator_matches / total_operators if total_operators > 0 else 0.0
        metrics['syntax_correctness'] = (metrics['json_validity'] + metrics['structure_validity']) / 2

        return metrics

    def _extract_operators(self, query: Dict[str, Any]) -> Set[str]:
        """Extract all operators used in query."""
        if '$search' not in query:
            return set()

        return self._extract_operators_recursive(query['$search'])

    def _extract_operators_recursive(self, obj: Any) -> Set[str]:
        """Recursively extract operators."""
        if not isinstance(obj, dict):
            return set()

        operators = set(obj.keys()) & self.VALID_SEARCH_OPERATORS

        # Recurse into compound clauses
        if 'compound' in obj and isinstance(obj['compound'], dict):
            for clause in self.VALID_COMPOUND_CLAUSES:
                if clause in obj['compound'] and isinstance(obj['compound'][clause], list):
                    for item in obj['compound'][clause]:
                        operators.update(self._extract_operators_recursive(item))

        return operators
