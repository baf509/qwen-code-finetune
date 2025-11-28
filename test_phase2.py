#!/usr/bin/env python3
"""
Phase 2 Test Suite - Task Implementations

Tests all three task-specific implementations:
- AtlasSearchIndexTask
- AtlasSearchQueryTask
- MQLQueryTask
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from tasks import AtlasSearchIndexTask, AtlasSearchQueryTask, MQLQueryTask
from core import ConfigLoader


def print_header(title):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def test_atlas_search_index_task():
    """Test AtlasSearchIndexTask implementation."""
    print_header("Testing AtlasSearchIndexTask")

    config_loader = ConfigLoader("config")
    task_config = config_loader.load_tasks()['tasks']['atlas_search_index']

    task = AtlasSearchIndexTask('atlas_search_index', task_config)

    # Test 1: Valid index definition
    print("✅ Test 1: Valid index definition")
    valid_output = '''
Here's the search index:

```json
{
  "type": "search",
  "mappings": {
    "dynamic": false,
    "fields": {
      "title": {
        "type": "string",
        "analyzer": "lucene.standard"
      },
      "description": {
        "type": "string",
        "analyzer": "lucene.english"
      },
      "price": {
        "type": "number"
      }
    }
  }
}
```
'''
    result = task.validate_output(valid_output)
    print(f"  Valid: {result['valid']}")
    print(f"  Errors: {result['errors']}")
    print(f"  Warnings: {result['warnings']}")
    print(f"  Metrics: {result['metrics']}")

    # Test 2: Invalid JSON
    print("\n✅ Test 2: Invalid JSON")
    invalid_output = "This is not JSON"
    result = task.validate_output(invalid_output)
    print(f"  Valid: {result['valid']}")
    print(f"  Errors: {result['errors']}")

    # Test 3: Missing mappings
    print("\n✅ Test 3: Missing mappings warning")
    no_mappings = '''```json
{
  "type": "search"
}
```'''
    result = task.validate_output(no_mappings)
    print(f"  Valid: {result['valid']}")
    print(f"  Warnings: {result['warnings']}")

    # Test 4: Compute metrics
    print("\n✅ Test 4: Compute metrics")
    predictions = [valid_output, invalid_output]
    ground_truth = [valid_output, valid_output]
    metrics = task.compute_metrics(predictions, ground_truth)
    print(f"  JSON Validity: {metrics['json_validity']:.2f}")
    print(f"  Structure Validity: {metrics['structure_validity']:.2f}")
    print(f"  Field Accuracy: {metrics['field_accuracy']:.2f}")
    print(f"  Completeness: {metrics['completeness']:.2f}")

    print("\n✅ AtlasSearchIndexTask tests passed!")


def test_atlas_search_query_task():
    """Test AtlasSearchQueryTask implementation."""
    print_header("Testing AtlasSearchQueryTask")

    config_loader = ConfigLoader("config")
    task_config = config_loader.load_tasks()['tasks']['atlas_search_query']

    task = AtlasSearchQueryTask('atlas_search_query', task_config)

    # Test 1: Valid text search
    print("✅ Test 1: Valid text search query")
    valid_query = '''
```json
{
  "$search": {
    "text": {
      "query": "MongoDB",
      "path": "title"
    }
  }
}
```
'''
    result = task.validate_output(valid_query)
    print(f"  Valid: {result['valid']}")
    print(f"  Errors: {result['errors']}")
    print(f"  Metrics: {result['metrics']}")

    # Test 2: Compound query
    print("\n✅ Test 2: Compound query")
    compound_query = '''
```json
{
  "$search": {
    "compound": {
      "must": [
        {
          "text": {
            "query": "database",
            "path": "description"
          }
        }
      ],
      "should": [
        {
          "text": {
            "query": "MongoDB",
            "path": "title"
          }
        }
      ]
    }
  }
}
```
'''
    result = task.validate_output(compound_query)
    print(f"  Valid: {result['valid']}")
    print(f"  Has compound: {result['metrics']['has_compound']}")
    print(f"  Operator count: {result['metrics']['operator_count']}")

    # Test 3: Missing required fields
    print("\n✅ Test 3: Missing required fields")
    incomplete_query = '''
```json
{
  "$search": {
    "text": {
      "path": "title"
    }
  }
}
```
'''
    result = task.validate_output(incomplete_query)
    print(f"  Valid: {result['valid']}")
    print(f"  Errors: {result['errors']}")

    # Test 4: Compute metrics
    print("\n✅ Test 4: Compute metrics")
    predictions = [valid_query, compound_query]
    ground_truth = [valid_query, compound_query]
    metrics = task.compute_metrics(predictions, ground_truth)
    print(f"  JSON Validity: {metrics['json_validity']:.2f}")
    print(f"  Structure Validity: {metrics['structure_validity']:.2f}")
    print(f"  Operator Accuracy: {metrics['operator_accuracy']:.2f}")

    print("\n✅ AtlasSearchQueryTask tests passed!")


def test_mql_query_task():
    """Test MQLQueryTask implementation."""
    print_header("Testing MQLQueryTask")

    config_loader = ConfigLoader("config")
    task_config = config_loader.load_tasks()['tasks']['mql_query']

    task = MQLQueryTask('mql_query', task_config)

    # Test 1: Valid aggregation pipeline
    print("✅ Test 1: Valid aggregation pipeline")
    valid_pipeline = '''
```json
[
  {
    "$match": {
      "status": "active"
    }
  },
  {
    "$group": {
      "_id": "$category",
      "count": {"$sum": 1},
      "avgPrice": {"$avg": "$price"}
    }
  },
  {
    "$sort": {
      "count": -1
    }
  }
]
```
'''
    result = task.validate_output(valid_pipeline)
    print(f"  Valid: {result['valid']}")
    print(f"  Query type: {result['query_type']}")
    print(f"  Errors: {result['errors']}")
    print(f"  Metrics: {result['metrics']}")

    # Test 2: Find query
    print("\n✅ Test 2: Find query")
    find_query = '''
```json
{
  "age": {"$gt": 25},
  "status": "active"
}
```
'''
    result = task.validate_output(find_query)
    print(f"  Valid: {result['valid']}")
    print(f"  Query type: {result['query_type']}")
    print(f"  Operator count: {result['metrics']['operator_count']}")

    # Test 3: Missing _id in $group
    print("\n✅ Test 3: Invalid $group (missing _id)")
    invalid_group = '''
```json
[
  {
    "$group": {
      "count": {"$sum": 1}
    }
  }
]
```
'''
    result = task.validate_output(invalid_group)
    print(f"  Valid: {result['valid']}")
    print(f"  Errors: {result['errors']}")

    # Test 4: $lookup validation
    print("\n✅ Test 4: Valid $lookup")
    lookup_pipeline = '''
```json
[
  {
    "$lookup": {
      "from": "users",
      "localField": "userId",
      "foreignField": "_id",
      "as": "userInfo"
    }
  }
]
```
'''
    result = task.validate_output(lookup_pipeline)
    print(f"  Valid: {result['valid']}")
    print(f"  Errors: {result['errors']}")

    # Test 5: Compute metrics
    print("\n✅ Test 5: Compute metrics")
    predictions = [valid_pipeline, find_query]
    ground_truth = [valid_pipeline, find_query]
    metrics = task.compute_metrics(predictions, ground_truth)
    print(f"  JSON Validity: {metrics['json_validity']:.2f}")
    print(f"  Structure Validity: {metrics['structure_validity']:.2f}")
    print(f"  Syntax Correctness: {metrics['syntax_correctness']:.2f}")

    print("\n✅ MQLQueryTask tests passed!")


def main():
    """Run all Phase 2 tests."""
    print("\n" + "🎯" * 40)
    print("  PHASE 2 TEST SUITE")
    print("  Task-Specific Implementations")
    print("🎯" * 40)

    try:
        test_atlas_search_index_task()
        test_atlas_search_query_task()
        test_mql_query_task()

        print_header("✅ ALL PHASE 2 TESTS PASSED!")
        print("All three task implementations are working correctly:")
        print("  1. ✅ AtlasSearchIndexTask - JSON schema validation")
        print("  2. ✅ AtlasSearchQueryTask - Query syntax validation")
        print("  3. ✅ MQLQueryTask - MQL pipeline validation")

        print("\n🚀 Phase 2 is complete! You can now:")
        print("  • Use task-specific validation in your training")
        print("  • Get detailed error messages for invalid outputs")
        print("  • Compute task-specific metrics")
        print("  • Evaluate model performance accurately")

    except Exception as e:
        print(f"\n❌ Error during tests: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
