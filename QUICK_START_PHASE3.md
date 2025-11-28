# Phase 3 Quick Start Guide

## Overview

Phase 3 provides automated benchmarking, multi-model comparison, and professional report generation.

## Quick Examples

### 1. Run a Benchmark

```python
from evaluation import BenchmarkRunner
from tasks import AtlasSearchIndexTask

# Initialize
runner = BenchmarkRunner("benchmarks")

# Run benchmark
result = runner.run_benchmark(
    model_path="/path/to/your/model",
    benchmark_name="atlas_search_index_benchmark.json",
    task_class=AtlasSearchIndexTask,
    model_name="My Fine-tuned Model"
)

# View results
print(f"Pass Rate: {result['summary']['pass_rate']:.1%}")
print(f"Passed: {result['summary']['passed']}/{result['summary']['total']}")

# Save results
runner.save_results("reports/my_results.json")
```

### 2. Compare Multiple Models

```python
from evaluation import BenchmarkRunner, ModelComparator
from tasks import AtlasSearchQueryTask

# Run benchmarks on 3 different models
runner = BenchmarkRunner("benchmarks")

results = []
for model_name in ["model_v1", "model_v2", "model_v3"]:
    result = runner.run_benchmark(
        model_path=f"/path/to/{model_name}",
        benchmark_name="atlas_search_query_benchmark.json",
        task_class=AtlasSearchQueryTask,
        model_name=model_name
    )
    results.append(result)

# Compare
comparator = ModelComparator()
comparison = comparator.compare_models(results, "Version Comparison")

print(f"Winner: {comparison['winner']}")

# Detailed analysis
detailed = comparator.compare_detailed(results)
```

### 3. Generate Reports

```python
from evaluation import ReportGenerator

# Initialize generator
generator = ReportGenerator("reports")

# Generate all report formats
html_file = generator.generate_html_report(
    results=results,
    comparison=comparison,
    report_name="my_evaluation"
)

json_file = generator.generate_json_report(
    results=results,
    comparison=comparison,
    report_name="my_evaluation"
)

md_file = generator.generate_markdown_summary(
    results=results,
    comparison=comparison,
    report_name="my_summary"
)

print(f"HTML Report: {html_file}")
print(f"JSON Report: {json_file}")
print(f"Markdown Summary: {md_file}")
```

### 4. Complete Workflow

```python
#!/usr/bin/env python3
"""Complete evaluation workflow example."""

from evaluation import BenchmarkRunner, ModelComparator, ReportGenerator
from tasks import AtlasSearchIndexTask, AtlasSearchQueryTask, MQLQueryTask

# Configuration
models = [
    {"path": "models/baseline", "name": "Baseline"},
    {"path": "models/finetuned_v1", "name": "Fine-tuned v1"},
    {"path": "models/finetuned_v2", "name": "Fine-tuned v2"}
]

benchmarks = [
    {"file": "atlas_search_index_benchmark.json", "task": AtlasSearchIndexTask},
    {"file": "atlas_search_query_benchmark.json", "task": AtlasSearchQueryTask},
    {"file": "mql_query_benchmark.json", "task": MQLQueryTask}
]

# Initialize
runner = BenchmarkRunner("benchmarks")
comparator = ModelComparator()
generator = ReportGenerator("reports")

# Run all benchmarks on all models
for benchmark in benchmarks:
    print(f"\n{'='*80}")
    print(f"Running: {benchmark['file']}")
    print(f"{'='*80}\n")

    results = []
    for model in models:
        result = runner.run_benchmark(
            model_path=model["path"],
            benchmark_name=benchmark["file"],
            task_class=benchmark["task"],
            model_name=model["name"]
        )
        results.append(result)

    # Compare models
    comparison = comparator.compare_models(results, f"Comparison: {benchmark['file']}")

    # Generate reports
    benchmark_name = benchmark['file'].replace('_benchmark.json', '')
    generator.generate_html_report(results, comparison, f"{benchmark_name}_report")
    generator.generate_json_report(results, comparison, f"{benchmark_name}_report")
    generator.generate_markdown_summary(results, comparison, f"{benchmark_name}_summary")

print("\n✅ All evaluations complete!")
print(f"📁 Reports saved to: reports/")
```

## Available Benchmarks

### 1. Atlas Search Index Benchmark
- **File**: `benchmarks/atlas_search_index_benchmark.json`
- **Test Cases**: 8
- **Task Class**: `AtlasSearchIndexTask`
- **Tests**: Basic text, facets, dates, nested docs, geo, multi-language, dynamic mapping, tokens

### 2. Atlas Search Query Benchmark
- **File**: `benchmarks/atlas_search_query_benchmark.json`
- **Test Cases**: 10
- **Task Class**: `AtlasSearchQueryTask`
- **Tests**: Text search, compound, range, autocomplete, fuzzy, wildcard, exists

### 3. MQL Query Benchmark
- **File**: `benchmarks/mql_query_benchmark.json`
- **Test Cases**: 15
- **Task Class**: `MQLQueryTask`
- **Tests**: Find queries, aggregation pipelines, $match, $group, $sort, $lookup, $unwind, etc.

## Report Formats

### HTML Reports
- **Location**: `reports/html/`
- **Features**: Modern design, progress bars, winner highlighting, detailed results
- **Best For**: Presentations, sharing with stakeholders

### JSON Reports
- **Location**: `reports/json/`
- **Features**: Structured data, full results, programmatic access
- **Best For**: Analysis, integration with other tools

### Markdown Summaries
- **Location**: `reports/`
- **Features**: Clean tables, easy to read, version control friendly
- **Best For**: Documentation, README files, GitHub

## Testing

Run the comprehensive test suite:

```bash
cd /root/qwen-code-finetune
source venv/bin/activate
python test_phase3.py
```

Expected output:
```
✅ ALL PHASE 3 TESTS PASSED!

Phase 3 implementation is complete and working correctly:
  1. ✅ BenchmarkRunner - Executes benchmarks on models
  2. ✅ ModelComparator - Compares multiple models
  3. ✅ ReportGenerator - Creates HTML/JSON/Markdown reports
  4. ✅ Multi-task benchmarking - Works for all three tasks
```

## Creating Custom Benchmarks

Create a new benchmark file in `benchmarks/`:

```json
{
  "name": "My Custom Benchmark",
  "description": "Description of what this tests",
  "task": "task_name",
  "version": "1.0",
  "test_cases": [
    {
      "name": "Test Case 1",
      "input": "Instruction for the model",
      "expected_output": {
        "key": "value"
      }
    },
    {
      "name": "Test Case 2",
      "input": "Another instruction",
      "expected_output": ["array", "of", "values"]
    }
  ]
}
```

Then run it:

```python
result = runner.run_benchmark(
    model_path="my_model",
    benchmark_name="my_custom_benchmark.json",
    task_class=MyTaskClass,
    model_name="My Model"
)
```

## Tips and Best Practices

### 1. Benchmark Naming
- Use descriptive names: `atlas_search_index_benchmark.json`
- Include task type in name for clarity
- Version benchmarks: `mql_query_benchmark_v2.json`

### 2. Model Comparison
- Always compare models on the same benchmark
- Use consistent naming for models
- Include baseline/reference model

### 3. Report Organization
- Create separate reports for each benchmark
- Use timestamps in report names
- Keep reports organized by date/version

### 4. Automated Evaluation
- Run benchmarks after every training run
- Track improvements over time
- Set up CI/CD for automated benchmarking

### 5. Benchmark Maintenance
- Regularly update benchmarks
- Add new test cases for edge cases
- Remove outdated/irrelevant tests

## Common Use Cases

### Use Case 1: Compare Training Runs
```python
# After training model v1
result_v1 = runner.run_benchmark(
    model_path="output/model_v1",
    benchmark_name="atlas_search_index_benchmark.json",
    task_class=AtlasSearchIndexTask,
    model_name="Training Run v1"
)

# After training model v2 with different hyperparameters
result_v2 = runner.run_benchmark(
    model_path="output/model_v2",
    benchmark_name="atlas_search_index_benchmark.json",
    task_class=AtlasSearchIndexTask,
    model_name="Training Run v2"
)

# Compare
comparator.compare_models([result_v1, result_v2], "v1 vs v2")
```

### Use Case 2: Track Improvements
```python
# Run benchmark on multiple versions
versions = ["v1.0", "v1.1", "v1.2", "v2.0"]
results = []

for version in versions:
    result = runner.run_benchmark(
        model_path=f"models/{version}",
        benchmark_name="mql_query_benchmark.json",
        task_class=MQLQueryTask,
        model_name=version
    )
    results.append(result)

# Generate progression report
generator.generate_html_report(results, comparator.compare_models(results, "Version History"))
```

### Use Case 3: A/B Testing
```python
# Compare different training approaches
approaches = [
    {"name": "Approach A: Low LR", "path": "models/low_lr"},
    {"name": "Approach B: High LR", "path": "models/high_lr"},
    {"name": "Approach C: Scheduler", "path": "models/scheduler"}
]

results = [
    runner.run_benchmark(
        model_path=approach["path"],
        benchmark_name="atlas_search_query_benchmark.json",
        task_class=AtlasSearchQueryTask,
        model_name=approach["name"]
    )
    for approach in approaches
]

comparison = comparator.compare_models(results, "A/B Test: Learning Rate")
detailed = comparator.compare_detailed(results)
```

## Troubleshooting

### Issue: Benchmark not found
**Solution**: Check that benchmark file exists in `benchmarks/` directory

### Issue: Task class error
**Solution**: Ensure you're using the correct task class for the benchmark type

### Issue: Model output format
**Solution**: The benchmark runner expects model output as string (JSON will be extracted)

### Issue: Reports not generated
**Solution**: Check that `reports/` directory exists and is writable

## Next Steps

- Read [PHASE3_SUMMARY.md](PHASE3_SUMMARY.md) for complete documentation
- Check example reports in `reports/` directory
- Create custom benchmarks for your use case
- Integrate into your training pipeline

---

**Phase 3 Features**:
- ✅ Automated benchmarking
- ✅ Multi-model comparison
- ✅ Professional reports (HTML/JSON/Markdown)
- ✅ 33 comprehensive test cases
- ✅ Production-ready evaluation system
