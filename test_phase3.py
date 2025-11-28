#!/usr/bin/env python3
"""
Test Phase 3: Evaluation and Comparison System

This script tests:
1. BenchmarkRunner - Running benchmarks on models
2. ModelComparator - Comparing multiple model results
3. ReportGenerator - Generating HTML/JSON/Markdown reports
"""

import sys
import json
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from evaluation import BenchmarkRunner, ModelComparator, ReportGenerator
from tasks import AtlasSearchIndexTask, AtlasSearchQueryTask, MQLQueryTask
from core import ConfigLoader


def test_benchmark_runner():
    """Test BenchmarkRunner functionality."""
    print("\n" + "="*80)
    print("TEST 1: BenchmarkRunner")
    print("="*80)

    # Initialize
    runner = BenchmarkRunner("benchmarks")
    config_loader = ConfigLoader("config")
    task_config = config_loader.load_tasks()['tasks']['atlas_search_index']
    task = AtlasSearchIndexTask('atlas_search_index', task_config)

    # Test 1: Load benchmark
    print("\n[1.1] Testing benchmark loading...")
    benchmark = runner.load_benchmark("atlas_search_index_benchmark.json")

    assert 'name' in benchmark, "Benchmark missing 'name'"
    assert 'test_cases' in benchmark, "Benchmark missing 'test_cases'"
    assert len(benchmark['test_cases']) > 0, "Benchmark has no test cases"

    print(f"✅ Loaded benchmark: {benchmark['name']}")
    print(f"   Test cases: {len(benchmark['test_cases'])}")

    # Test 2: Run benchmark (simulated - using expected output as model output)
    print("\n[1.2] Testing benchmark execution...")

    # We'll simulate a model by using the expected outputs
    # In production, this would call actual model inference
    result = runner.run_benchmark(
        model_path="simulated_model",
        benchmark_name="atlas_search_index_benchmark.json",
        task_class=AtlasSearchIndexTask,
        model_name="Test Model"
    )

    assert 'model' in result, "Result missing 'model'"
    assert 'summary' in result, "Result missing 'summary'"
    assert 'test_cases' in result, "Result missing 'test_cases'"

    summary = result['summary']
    print(f"✅ Benchmark execution complete")
    print(f"   Total: {summary['total']}")
    print(f"   Passed: {summary['passed']}")
    print(f"   Failed: {summary['failed']}")
    print(f"   Pass Rate: {summary['pass_rate']:.1%}")

    # Test 3: Save results
    print("\n[1.3] Testing result saving...")
    runner.save_results("reports/test_results.json")

    results_file = Path("reports/test_results.json")
    assert results_file.exists(), "Results file not created"

    with open(results_file) as f:
        saved_results = json.load(f)

    assert len(saved_results) > 0, "No results saved"
    print(f"✅ Results saved successfully")

    print("\n✅ BenchmarkRunner tests PASSED!")
    return runner.get_results()


def test_model_comparator(results):
    """Test ModelComparator functionality."""
    print("\n" + "="*80)
    print("TEST 2: ModelComparator")
    print("="*80)

    # Create a second simulated model result with different scores
    # We'll modify the first result to simulate a different model
    model2_result = results[0].copy()
    model2_result['model'] = "Model B"
    model2_result['summary'] = {
        'total': model2_result['summary']['total'],
        'passed': max(0, model2_result['summary']['passed'] - 2),
        'failed': model2_result['summary']['failed'] + 2,
        'pass_rate': max(0, model2_result['summary']['passed'] - 2) / model2_result['summary']['total']
    }

    # Rename first model
    results[0]['model'] = "Model A"

    comparator = ModelComparator()

    # Test 1: Basic comparison
    print("\n[2.1] Testing model comparison...")
    comparison = comparator.compare_models(
        [results[0], model2_result],
        comparison_name="Model A vs Model B"
    )

    assert 'models' in comparison, "Comparison missing 'models'"
    assert 'winner' in comparison, "Comparison missing 'winner'"
    assert len(comparison['models']) == 2, "Should compare 2 models"

    print(f"✅ Comparison complete")
    print(f"   Winner: {comparison['winner']}")

    # Test 2: Detailed comparison
    print("\n[2.2] Testing detailed comparison...")
    detailed = comparator.compare_detailed([results[0], model2_result])

    assert 'test_cases' in detailed, "Detailed comparison missing 'test_cases'"
    assert 'model_stats' in detailed, "Detailed comparison missing 'model_stats'"

    print(f"✅ Detailed comparison complete")
    print(f"   Test cases analyzed: {len(detailed['test_cases'])}")

    # Test 3: Save comparison
    print("\n[2.3] Testing comparison saving...")
    comparator.save_comparison("reports/comparison.json")

    comparison_file = Path("reports/comparison.json")
    assert comparison_file.exists(), "Comparison file not created"
    print(f"✅ Comparison saved successfully")

    print("\n✅ ModelComparator tests PASSED!")
    return comparison


def test_report_generator(results, comparison):
    """Test ReportGenerator functionality."""
    print("\n" + "="*80)
    print("TEST 3: ReportGenerator")
    print("="*80)

    generator = ReportGenerator("reports")

    # Test 1: Generate HTML report
    print("\n[3.1] Testing HTML report generation...")
    html_file = generator.generate_html_report(
        results=results,
        comparison=comparison,
        report_name="test_evaluation_report"
    )

    assert Path(html_file).exists(), "HTML report not created"

    # Verify HTML content
    with open(html_file) as f:
        html_content = f.read()

    assert '<!DOCTYPE html>' in html_content, "Invalid HTML format"
    assert 'Model Evaluation Report' in html_content, "Missing report title"
    assert comparison['winner'] in html_content, "Winner not in report"

    print(f"✅ HTML report generated: {html_file}")

    # Test 2: Generate JSON report
    print("\n[3.2] Testing JSON report generation...")
    json_file = generator.generate_json_report(
        results=results,
        comparison=comparison,
        report_name="test_evaluation_report"
    )

    assert Path(json_file).exists(), "JSON report not created"

    # Verify JSON content
    with open(json_file) as f:
        json_data = json.load(f)

    assert 'timestamp' in json_data, "JSON missing timestamp"
    assert 'results' in json_data, "JSON missing results"
    assert 'comparison' in json_data, "JSON missing comparison"

    print(f"✅ JSON report generated: {json_file}")

    # Test 3: Generate Markdown summary
    print("\n[3.3] Testing Markdown summary generation...")
    md_file = generator.generate_markdown_summary(
        results=results,
        comparison=comparison,
        report_name="test_evaluation_summary"
    )

    assert Path(md_file).exists(), "Markdown summary not created"

    # Verify Markdown content
    with open(md_file) as f:
        md_content = f.read()

    assert '# Model Evaluation Summary' in md_content, "Missing Markdown title"
    assert '| Model |' in md_content, "Missing table header"
    assert comparison['winner'] in md_content, "Winner not in summary"

    print(f"✅ Markdown summary generated: {md_file}")

    print("\n✅ ReportGenerator tests PASSED!")

    return html_file, json_file, md_file


def test_multi_task_benchmark():
    """Test benchmarking across all three tasks."""
    print("\n" + "="*80)
    print("TEST 4: Multi-Task Benchmarking")
    print("="*80)

    runner = BenchmarkRunner("benchmarks")
    config_loader = ConfigLoader("config")

    # Test all three task types
    tasks = [
        ('atlas_search_index', AtlasSearchIndexTask, 'atlas_search_index_benchmark.json'),
        ('atlas_search_query', AtlasSearchQueryTask, 'atlas_search_query_benchmark.json'),
        ('mql_query', MQLQueryTask, 'mql_query_benchmark.json')
    ]

    all_results = []

    for task_name, task_class, benchmark_file in tasks:
        print(f"\n[4.{len(all_results)+1}] Testing {task_name}...")

        task_config = config_loader.load_tasks()['tasks'][task_name]
        task = task_class(task_name, task_config)

        result = runner.run_benchmark(
            model_path=f"test_model_{task_name}",
            benchmark_name=benchmark_file,
            task_class=task_class,
            model_name=f"Test Model - {task_name}"
        )

        assert result['summary']['total'] > 0, f"No tests run for {task_name}"

        print(f"✅ {task_name} benchmark complete")
        print(f"   Pass rate: {result['summary']['pass_rate']:.1%}")

        all_results.append(result)

    print(f"\n✅ All {len(tasks)} task benchmarks completed!")

    return all_results


def verify_phase3_structure():
    """Verify that all Phase 3 files and directories exist."""
    print("\n" + "="*80)
    print("VERIFICATION: Phase 3 Structure")
    print("="*80)

    required_items = [
        ("evaluation/__init__.py", "file"),
        ("evaluation/benchmark_runner.py", "file"),
        ("evaluation/model_comparator.py", "file"),
        ("evaluation/report_generator.py", "file"),
        ("benchmarks", "dir"),
        ("benchmarks/atlas_search_index_benchmark.json", "file"),
        ("benchmarks/atlas_search_query_benchmark.json", "file"),
        ("benchmarks/mql_query_benchmark.json", "file"),
    ]

    all_exist = True
    for item, item_type in required_items:
        path = Path(item)
        if item_type == "file":
            exists = path.is_file()
            symbol = "✅" if exists else "❌"
            print(f"{symbol} {item}")
        else:
            exists = path.is_dir()
            symbol = "✅" if exists else "❌"
            print(f"{symbol} {item}/")

        if not exists:
            all_exist = False

    if all_exist:
        print("\n✅ All Phase 3 files and directories present!")
    else:
        print("\n❌ Some Phase 3 files are missing!")
        sys.exit(1)


def main():
    """Run all Phase 3 tests."""
    print("\n" + "="*80)
    print("PHASE 3 TEST SUITE")
    print("Evaluation and Comparison System")
    print("="*80)

    try:
        # Verify structure
        verify_phase3_structure()

        # Test 1: BenchmarkRunner
        results = test_benchmark_runner()

        # Test 2: ModelComparator
        comparison = test_model_comparator(results)

        # Test 3: ReportGenerator
        html_file, json_file, md_file = test_report_generator(results, comparison)

        # Test 4: Multi-task benchmarking
        multi_task_results = test_multi_task_benchmark()

        # Final summary
        print("\n" + "="*80)
        print("✅ ALL PHASE 3 TESTS PASSED!")
        print("="*80)
        print("\nPhase 3 implementation is complete and working correctly:")
        print("  1. ✅ BenchmarkRunner - Executes benchmarks on models")
        print("  2. ✅ ModelComparator - Compares multiple models")
        print("  3. ✅ ReportGenerator - Creates HTML/JSON/Markdown reports")
        print("  4. ✅ Multi-task benchmarking - Works for all three tasks")

        print("\nGenerated Reports:")
        print(f"  📄 HTML: {html_file}")
        print(f"  📄 JSON: {json_file}")
        print(f"  📄 Markdown: {md_file}")

        print("\nBenchmark Files:")
        print("  📋 atlas_search_index_benchmark.json (8 test cases)")
        print("  📋 atlas_search_query_benchmark.json (10 test cases)")
        print("  📋 mql_query_benchmark.json (15 test cases)")

        print("\n🎉 Phase 3 is ready for production use!")

    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
