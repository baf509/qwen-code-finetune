#!/usr/bin/env python3
"""
MQL Query Task Implementation

Validates and evaluates MongoDB Query Language (MQL) generation with:
- MQL syntax validation
- Aggregation pipeline validation
- Stage order checking
- Operator validation
"""

import json
import re
from typing import Dict, Any, List, Optional, Set
from .base_task import BaseTask


class MQLQueryTask(BaseTask):
    """Task for generating and validating MongoDB Query Language queries."""

    # Valid aggregation pipeline stages
    VALID_STAGES = {
        '$addFields', '$bucket', '$bucketAuto', '$changeStream',
        '$collStats', '$count', '$densify', '$documents', '$facet',
        '$fill', '$geoNear', '$graphLookup', '$group', '$indexStats',
        '$limit', '$listSessions', '$lookup', '$match', '$merge',
        '$out', '$planCacheStats', '$project', '$redact', '$replaceRoot',
        '$replaceWith', '$sample', '$search', '$searchMeta', '$set',
        '$setWindowFields', '$skip', '$sort', '$sortByCount',
        '$unionWith', '$unset', '$unwind', '$vectorSearch'
    }

    # Stages that should typically come early in pipeline
    EARLY_STAGES = {'$match', '$limit', '$skip', '$geoNear', '$search', '$vectorSearch'}

    # Stages that must be last
    TERMINAL_STAGES = {'$out', '$merge'}

    # Common query operators
    VALID_QUERY_OPERATORS = {
        # Comparison
        '$eq', '$ne', '$gt', '$gte', '$lt', '$lte', '$in', '$nin',
        # Logical
        '$and', '$or', '$not', '$nor',
        # Element
        '$exists', '$type',
        # Evaluation
        '$expr', '$jsonSchema', '$mod', '$regex', '$text', '$where',
        # Geospatial
        '$geoIntersects', '$geoWithin', '$near', '$nearSphere',
        # Array
        '$all', '$elemMatch', '$size',
        # Bitwise
        '$bitsAllClear', '$bitsAllSet', '$bitsAnyClear', '$bitsAnySet',
        # Comments
        '$comment'
    }

    # Common aggregation operators
    VALID_AGG_OPERATORS = {
        # Arithmetic
        '$abs', '$add', '$ceil', '$divide', '$exp', '$floor', '$ln',
        '$log', '$log10', '$mod', '$multiply', '$pow', '$round',
        '$sqrt', '$subtract', '$trunc',
        # Array
        '$arrayElemAt', '$arrayToObject', '$concatArrays', '$filter',
        '$first', '$in', '$indexOfArray', '$isArray', '$last', '$map',
        '$objectToArray', '$range', '$reduce', '$reverseArray', '$size',
        '$slice', '$zip',
        # Boolean
        '$and', '$not', '$or',
        # Comparison
        '$cmp', '$eq', '$gt', '$gte', '$lt', '$lte', '$ne',
        # Conditional
        '$cond', '$ifNull', '$switch',
        # Date
        '$dateAdd', '$dateDiff', '$dateFromParts', '$dateFromString',
        '$dateToParts', '$dateToString', '$dateTrunc', '$dayOfMonth',
        '$dayOfWeek', '$dayOfYear', '$hour', '$isoDayOfWeek', '$isoWeek',
        '$isoWeekYear', '$millisecond', '$minute', '$month', '$second',
        '$toDate', '$week', '$year',
        # String
        '$concat', '$dateFromString', '$dateToString', '$indexOfBytes',
        '$indexOfCP', '$ltrim', '$regexFind', '$regexFindAll', '$regexMatch',
        '$replaceOne', '$replaceAll', '$rtrim', '$split', '$strLenBytes',
        '$strLenCP', '$strcasecmp', '$substr', '$substrBytes', '$substrCP',
        '$toLower', '$toString', '$trim', '$toUpper',
        # Type
        '$convert', '$isNumber', '$toBool', '$toDecimal', '$toDouble',
        '$toInt', '$toLong', '$toObjectId', '$toString', '$type',
        # Accumulators
        '$avg', '$max', '$min', '$sum', '$stdDevPop', '$stdDevSamp',
        '$push', '$addToSet', '$mergeObjects',
        # Other
        '$let', '$literal', '$getField', '$rand', '$sampleRate'
    }

    def __init__(self, task_name: str, task_config: Dict[str, Any]):
        """Initialize the MQL Query task."""
        super().__init__(task_name, task_config)

    def validate_output(self, output: str) -> Dict[str, Any]:
        """
        Validate model output for MQL query.

        Args:
            output: Model-generated query (JSON, array, or text with JSON)

        Returns:
            Validation results with errors, warnings, and metrics
        """
        result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'metrics': {},
            'parsed_json': None,
            'query_type': None
        }

        # Extract JSON from output
        parsed_json = self.extract_json(output)

        if parsed_json is None:
            result['valid'] = False
            result['errors'].append("No valid JSON found in output")
            return result

        result['parsed_json'] = parsed_json

        # Determine query type
        if isinstance(parsed_json, list):
            result['query_type'] = 'aggregation'
            self._validate_aggregation_pipeline(parsed_json, result)
        elif isinstance(parsed_json, dict):
            result['query_type'] = 'find'
            self._validate_find_query(parsed_json, result)
        else:
            result['valid'] = False
            result['errors'].append("Query must be an object or array")

        return result

    def _validate_aggregation_pipeline(self, pipeline: List[Dict[str, Any]], result: Dict[str, Any]):
        """Validate aggregation pipeline."""
        if not pipeline:
            result['warnings'].append("Empty pipeline")
            return

        if not all(isinstance(stage, dict) for stage in pipeline):
            result['errors'].append("All pipeline stages must be objects")
            result['valid'] = False
            return

        # Validate each stage
        for i, stage in enumerate(pipeline):
            self._validate_pipeline_stage(stage, i, len(pipeline), result)

        # Compute pipeline metrics
        result['metrics']['stage_count'] = len(pipeline)
        result['metrics']['has_match'] = any('$match' in stage for stage in pipeline)
        result['metrics']['has_group'] = any('$group' in stage for stage in pipeline)
        result['metrics']['has_sort'] = any('$sort' in stage for stage in pipeline)
        result['metrics']['has_project'] = any('$project' in stage for stage in pipeline)

    def _validate_pipeline_stage(
        self,
        stage: Dict[str, Any],
        index: int,
        total_stages: int,
        result: Dict[str, Any]
    ):
        """Validate a single pipeline stage."""
        if len(stage) != 1:
            result['warnings'].append(
                f"Stage {index} has {len(stage)} operators (should have exactly 1)"
            )

        stage_name = list(stage.keys())[0] if stage else None

        if not stage_name:
            result['errors'].append(f"Stage {index} is empty")
            result['valid'] = False
            return

        # Check if valid stage
        if stage_name not in self.VALID_STAGES:
            result['warnings'].append(f"Stage {index} uses non-standard operator: {stage_name}")

        # Validate stage positioning
        if stage_name in self.TERMINAL_STAGES and index < total_stages - 1:
            result['warnings'].append(
                f"Stage {index} ({stage_name}) is terminal but not last in pipeline"
            )

        # Stage-specific validation
        if stage_name == '$match':
            self._validate_match_stage(stage['$match'], result, index)
        elif stage_name == '$group':
            self._validate_group_stage(stage['$group'], result, index)
        elif stage_name == '$sort':
            self._validate_sort_stage(stage['$sort'], result, index)
        elif stage_name == '$project':
            self._validate_project_stage(stage['$project'], result, index)
        elif stage_name == '$lookup':
            self._validate_lookup_stage(stage['$lookup'], result, index)

    def _validate_match_stage(self, match_def: Any, result: Dict[str, Any], index: int):
        """Validate $match stage."""
        if not isinstance(match_def, dict):
            result['errors'].append(f"Stage {index} ($match) must be an object")
            result['valid'] = False
            return

        # Check for query operators
        self._validate_query_operators(match_def, result, f"$match[{index}]")

    def _validate_group_stage(self, group_def: Any, result: Dict[str, Any], index: int):
        """Validate $group stage."""
        if not isinstance(group_def, dict):
            result['errors'].append(f"Stage {index} ($group) must be an object")
            result['valid'] = False
            return

        # Check for _id field
        if '_id' not in group_def:
            result['errors'].append(f"Stage {index} ($group) missing required '_id' field")
            result['valid'] = False

        # Validate accumulator expressions
        for field, expr in group_def.items():
            if field != '_id' and isinstance(expr, dict):
                self._validate_accumulator(expr, result, f"$group[{index}].{field}")

    def _validate_sort_stage(self, sort_def: Any, result: Dict[str, Any], index: int):
        """Validate $sort stage."""
        if not isinstance(sort_def, dict):
            result['errors'].append(f"Stage {index} ($sort) must be an object")
            result['valid'] = False
            return

        # Check sort values are 1 or -1
        for field, direction in sort_def.items():
            if direction not in [1, -1]:
                result['warnings'].append(
                    f"Stage {index} ($sort) field '{field}' has unusual direction: {direction}"
                )

    def _validate_project_stage(self, project_def: Any, result: Dict[str, Any], index: int):
        """Validate $project stage."""
        if not isinstance(project_def, dict):
            result['errors'].append(f"Stage {index} ($project) must be an object")
            result['valid'] = False

    def _validate_lookup_stage(self, lookup_def: Any, result: Dict[str, Any], index: int):
        """Validate $lookup stage."""
        if not isinstance(lookup_def, dict):
            result['errors'].append(f"Stage {index} ($lookup) must be an object")
            result['valid'] = False
            return

        # Check required fields
        required = ['from', 'as']
        missing = [f for f in required if f not in lookup_def]

        if missing:
            result['errors'].append(
                f"Stage {index} ($lookup) missing required fields: {missing}"
            )
            result['valid'] = False

        # Check for either localField/foreignField or pipeline
        has_fields = 'localField' in lookup_def and 'foreignField' in lookup_def
        has_pipeline = 'pipeline' in lookup_def

        if not has_fields and not has_pipeline:
            result['warnings'].append(
                f"Stage {index} ($lookup) should have either localField/foreignField or pipeline"
            )

    def _validate_find_query(self, query: Dict[str, Any], result: Dict[str, Any]):
        """Validate find query."""
        self._validate_query_operators(query, result, "find")

        # Compute query metrics
        result['metrics']['operator_count'] = self._count_operators(query)
        result['metrics']['nesting_depth'] = self._calculate_nesting_depth(query)

    def _validate_query_operators(self, query: Dict[str, Any], result: Dict[str, Any], path: str):
        """Validate query operators recursively."""
        for key, value in query.items():
            if key.startswith('$'):
                # It's an operator
                if key not in self.VALID_QUERY_OPERATORS:
                    result['warnings'].append(f"{path} uses non-standard operator: {key}")

                # Recursively validate operator value
                if isinstance(value, dict):
                    self._validate_query_operators(value, result, f"{path}.{key}")
                elif isinstance(value, list):
                    for i, item in enumerate(value):
                        if isinstance(item, dict):
                            self._validate_query_operators(item, result, f"{path}.{key}[{i}]")

    def _validate_accumulator(self, expr: Dict[str, Any], result: Dict[str, Any], path: str):
        """Validate accumulator expression."""
        for operator in expr.keys():
            if operator.startswith('$') and operator not in self.VALID_AGG_OPERATORS:
                result['warnings'].append(f"{path} uses non-standard operator: {operator}")

    def _count_operators(self, obj: Any) -> int:
        """Count total number of operators."""
        if not isinstance(obj, dict):
            return 0

        count = sum(1 for k in obj.keys() if k.startswith('$'))

        for value in obj.values():
            if isinstance(value, dict):
                count += self._count_operators(value)
            elif isinstance(value, list):
                count += sum(self._count_operators(item) for item in value if isinstance(item, dict))

        return count

    def _calculate_nesting_depth(self, obj: Any, current_depth: int = 0) -> int:
        """Calculate maximum nesting depth."""
        if not isinstance(obj, dict):
            return current_depth

        max_depth = current_depth

        for value in obj.values():
            if isinstance(value, dict):
                depth = self._calculate_nesting_depth(value, current_depth + 1)
                max_depth = max(max_depth, depth)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        depth = self._calculate_nesting_depth(item, current_depth + 1)
                        max_depth = max(max_depth, depth)

        return max_depth

    def compute_metrics(
        self,
        predictions: List[str],
        ground_truth: List[str]
    ) -> Dict[str, float]:
        """
        Compute evaluation metrics for MQL query generation.

        Args:
            predictions: List of model-generated queries
            ground_truth: List of correct queries

        Returns:
            Dictionary of metric scores
        """
        metrics = {
            'json_validity': 0.0,
            'structure_validity': 0.0,
            'syntax_correctness': 0.0,
            'stage_accuracy': 0.0
        }

        if not predictions:
            return metrics

        valid_json_count = 0
        valid_structure_count = 0
        total_stage_matches = 0
        total_stages = 0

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

            # Compare stages if both are aggregation pipelines
            if (pred_result['query_type'] == 'aggregation' and
                isinstance(truth_json, list)):
                pred_stages = self._extract_stage_names(pred_result['parsed_json'])
                truth_stages = self._extract_stage_names(truth_json)

                if truth_stages:
                    matches = len(pred_stages & truth_stages)
                    total_stage_matches += matches
                    total_stages += len(truth_stages)

        # Calculate metrics
        n = len(predictions)
        metrics['json_validity'] = valid_json_count / n
        metrics['structure_validity'] = valid_structure_count / n
        metrics['syntax_correctness'] = (metrics['json_validity'] + metrics['structure_validity']) / 2
        metrics['stage_accuracy'] = total_stage_matches / total_stages if total_stages > 0 else 0.0

        return metrics

    def _extract_stage_names(self, pipeline: List[Dict[str, Any]]) -> Set[str]:
        """Extract stage names from pipeline."""
        stages = set()
        for stage in pipeline:
            if isinstance(stage, dict):
                stages.update(stage.keys())
        return stages
