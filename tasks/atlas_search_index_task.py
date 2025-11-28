#!/usr/bin/env python3
"""
Atlas Search Index Task Implementation

Validates and evaluates Atlas Search index definitions with:
- JSON schema validation
- Field type checking
- Analyzer validation
- Index completeness metrics
"""

import json
import re
from typing import Dict, Any, List, Optional
from .base_task import BaseTask


class AtlasSearchIndexTask(BaseTask):
    """Task for generating and validating Atlas Search index definitions."""

    # Valid field types in Atlas Search
    VALID_FIELD_TYPES = {
        'string', 'number', 'date', 'boolean', 'objectId',
        'stringFacet', 'numberFacet', 'dateFacet',
        'geo', 'autocomplete', 'token', 'document'
    }

    # Valid analyzers
    VALID_ANALYZERS = {
        'lucene.standard', 'lucene.simple', 'lucene.whitespace',
        'lucene.keyword', 'lucene.arabic', 'lucene.armenian',
        'lucene.basque', 'lucene.bengali', 'lucene.brazilian',
        'lucene.bulgarian', 'lucene.catalan', 'lucene.chinese',
        'lucene.cjk', 'lucene.czech', 'lucene.danish',
        'lucene.dutch', 'lucene.english', 'lucene.finnish',
        'lucene.french', 'lucene.galician', 'lucene.german',
        'lucene.greek', 'lucene.hindi', 'lucene.hungarian',
        'lucene.indonesian', 'lucene.irish', 'lucene.italian',
        'lucene.latvian', 'lucene.lithuanian', 'lucene.norwegian',
        'lucene.persian', 'lucene.portuguese', 'lucene.romanian',
        'lucene.russian', 'lucene.sorani', 'lucene.spanish',
        'lucene.swedish', 'lucene.thai', 'lucene.turkish',
        'lucene.kuromoji', 'lucene.morfologik', 'lucene.nori'
    }

    def __init__(self, task_name: str, task_config: Dict[str, Any]):
        """Initialize the Atlas Search Index task."""
        super().__init__(task_name, task_config)

    def validate_output(self, output: str) -> Dict[str, Any]:
        """
        Validate model output for Atlas Search index definition.

        Args:
            output: Model-generated index definition (JSON or text with JSON)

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

        # Validate JSON structure
        self._validate_structure(parsed_json, result)

        # Validate mappings if present
        if 'mappings' in parsed_json:
            self._validate_mappings(parsed_json['mappings'], result)

        # Validate analyzers if present
        if 'analyzers' in parsed_json:
            self._validate_analyzers(parsed_json['analyzers'], result)

        # Compute completeness metrics
        result['metrics']['has_mappings'] = 'mappings' in parsed_json
        result['metrics']['has_dynamic'] = 'mappings' in parsed_json and \
            'dynamic' in parsed_json['mappings']
        result['metrics']['field_count'] = self._count_fields(parsed_json)
        result['metrics']['has_analyzers'] = 'analyzers' in parsed_json
        result['metrics']['analyzer_count'] = len(parsed_json.get('analyzers', []))

        return result

    def _validate_structure(self, index_def: Dict[str, Any], result: Dict[str, Any]):
        """Validate basic index structure."""
        # Check for required top-level fields
        if 'mappings' not in index_def:
            result['warnings'].append("No 'mappings' field found - index may be incomplete")

        # Validate type field if present
        if 'type' in index_def:
            if index_def['type'] not in ['search', 'vectorSearch']:
                result['errors'].append(f"Invalid type: {index_def['type']} (must be 'search' or 'vectorSearch')")
                result['valid'] = False

    def _validate_mappings(self, mappings: Dict[str, Any], result: Dict[str, Any]):
        """Validate mappings section."""
        # Check for fields
        if 'fields' not in mappings and 'dynamic' not in mappings:
            result['warnings'].append("Mappings has neither 'fields' nor 'dynamic' - may be incomplete")

        # Validate dynamic mapping if present
        if 'dynamic' in mappings:
            if not isinstance(mappings['dynamic'], bool):
                result['errors'].append("'dynamic' must be a boolean")
                result['valid'] = False

        # Validate field definitions
        if 'fields' in mappings:
            if not isinstance(mappings['fields'], dict):
                result['errors'].append("'fields' must be an object")
                result['valid'] = False
            else:
                self._validate_fields(mappings['fields'], result)

    def _validate_fields(self, fields: Dict[str, Any], result: Dict[str, Any], path: str = ""):
        """Recursively validate field definitions."""
        for field_name, field_def in fields.items():
            current_path = f"{path}.{field_name}" if path else field_name

            if not isinstance(field_def, dict):
                result['errors'].append(f"Field '{current_path}' definition must be an object")
                result['valid'] = False
                continue

            # Validate type
            if 'type' in field_def:
                field_type = field_def['type']
                if field_type not in self.VALID_FIELD_TYPES:
                    result['warnings'].append(
                        f"Field '{current_path}' has unusual type: {field_type}"
                    )

                # Validate analyzer for string fields
                if field_type == 'string' and 'analyzer' in field_def:
                    analyzer = field_def['analyzer']
                    if analyzer not in self.VALID_ANALYZERS:
                        result['warnings'].append(
                            f"Field '{current_path}' uses non-standard analyzer: {analyzer}"
                        )

            # Validate nested fields for document type
            if field_def.get('type') == 'document' and 'fields' in field_def:
                self._validate_fields(field_def['fields'], result, current_path)

    def _validate_analyzers(self, analyzers: List[Dict[str, Any]], result: Dict[str, Any]):
        """Validate custom analyzer definitions."""
        if not isinstance(analyzers, list):
            result['errors'].append("'analyzers' must be an array")
            result['valid'] = False
            return

        for i, analyzer in enumerate(analyzers):
            if not isinstance(analyzer, dict):
                result['errors'].append(f"Analyzer {i} must be an object")
                result['valid'] = False
                continue

            # Check required fields
            if 'name' not in analyzer:
                result['errors'].append(f"Analyzer {i} missing required 'name' field")
                result['valid'] = False

            if 'charFilters' not in analyzer and 'tokenizer' not in analyzer and 'tokenFilters' not in analyzer:
                result['warnings'].append(f"Analyzer '{analyzer.get('name', i)}' has no filters or tokenizer")

    def _count_fields(self, index_def: Dict[str, Any]) -> int:
        """Count total number of fields in index definition."""
        count = 0

        if 'mappings' in index_def and 'fields' in index_def['mappings']:
            count = self._count_fields_recursive(index_def['mappings']['fields'])

        return count

    def _count_fields_recursive(self, fields: Dict[str, Any]) -> int:
        """Recursively count fields including nested fields."""
        count = len(fields)

        for field_def in fields.values():
            if isinstance(field_def, dict) and 'fields' in field_def:
                count += self._count_fields_recursive(field_def['fields'])

        return count

    def compute_metrics(
        self,
        predictions: List[str],
        ground_truth: List[str]
    ) -> Dict[str, float]:
        """
        Compute evaluation metrics for Atlas Search index generation.

        Args:
            predictions: List of model-generated index definitions
            ground_truth: List of correct index definitions

        Returns:
            Dictionary of metric scores
        """
        metrics = {
            'json_validity': 0.0,
            'structure_validity': 0.0,
            'field_accuracy': 0.0,
            'analyzer_accuracy': 0.0,
            'completeness': 0.0
        }

        if not predictions:
            return metrics

        valid_json_count = 0
        valid_structure_count = 0
        total_field_matches = 0
        total_fields = 0
        total_analyzer_matches = 0
        total_analyzers = 0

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

            # Compare fields if both are valid
            if pred_result['parsed_json'] and truth_json:
                pred_fields = self._extract_field_names(pred_result['parsed_json'])
                truth_fields = self._extract_field_names(truth_json)

                if truth_fields:
                    matches = len(pred_fields & truth_fields)
                    total_field_matches += matches
                    total_fields += len(truth_fields)

                # Compare analyzers
                pred_analyzers = set(a['name'] for a in pred_result['parsed_json'].get('analyzers', [])
                                    if isinstance(a, dict) and 'name' in a)
                truth_analyzers = set(a['name'] for a in truth_json.get('analyzers', [])
                                     if isinstance(a, dict) and 'name' in a)

                if truth_analyzers:
                    matches = len(pred_analyzers & truth_analyzers)
                    total_analyzer_matches += matches
                    total_analyzers += len(truth_analyzers)

        # Calculate metrics
        n = len(predictions)
        metrics['json_validity'] = valid_json_count / n
        metrics['structure_validity'] = valid_structure_count / n
        metrics['field_accuracy'] = total_field_matches / total_fields if total_fields > 0 else 0.0
        metrics['analyzer_accuracy'] = total_analyzer_matches / total_analyzers if total_analyzers > 0 else 1.0
        metrics['completeness'] = (metrics['json_validity'] + metrics['structure_validity'] +
                                  metrics['field_accuracy']) / 3

        return metrics

    def _extract_field_names(self, index_def: Dict[str, Any]) -> set:
        """Extract all field names from index definition."""
        fields = set()

        if 'mappings' in index_def and 'fields' in index_def['mappings']:
            fields = self._extract_field_names_recursive(index_def['mappings']['fields'])

        return fields

    def _extract_field_names_recursive(self, fields_dict: Dict[str, Any], prefix: str = "") -> set:
        """Recursively extract field names including nested fields."""
        field_names = set()

        for field_name, field_def in fields_dict.items():
            full_name = f"{prefix}.{field_name}" if prefix else field_name
            field_names.add(full_name)

            if isinstance(field_def, dict) and 'fields' in field_def:
                nested = self._extract_field_names_recursive(field_def['fields'], full_name)
                field_names.update(nested)

        return field_names
