#!/usr/bin/env python3
"""
Benchmark Runner for Model Evaluation

Runs benchmark suites on models and collects results.
"""

import json
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime


class BenchmarkRunner:
    """Run benchmarks on models and collect results."""

    def __init__(self, benchmarks_dir: str = "benchmarks"):
        """
        Initialize benchmark runner.

        Args:
            benchmarks_dir: Directory containing benchmark files
        """
        self.benchmarks_dir = Path(benchmarks_dir)
        self.results = []

    def load_benchmark(self, benchmark_file: str) -> Dict[str, Any]:
        """
        Load a benchmark file.

        Args:
            benchmark_file: Path to benchmark JSON file

        Returns:
            Benchmark data with test cases
        """
        filepath = self.benchmarks_dir / benchmark_file
        with open(filepath, 'r') as f:
            return json.load(f)

    def run_benchmark(
        self,
        model_path: str,
        benchmark_name: str,
        task_class,
        model_name: str = None
    ) -> Dict[str, Any]:
        """
        Run a benchmark on a model.

        Args:
            model_path: Path to the model
            benchmark_name: Name of the benchmark file
            task_class: Task class for validation
            model_name: Optional name for the model

        Returns:
            Benchmark results
        """
        print(f"\n{'='*80}")
        print(f"Running Benchmark: {benchmark_name}")
        print(f"Model: {model_name or model_path}")
        print(f"{'='*80}\n")

        # Load benchmark
        benchmark = self.load_benchmark(benchmark_name)

        # Initialize results
        result = {
            'model': model_name or model_path,
            'model_path': model_path,
            'benchmark': benchmark_name,
            'task': benchmark.get('task', 'unknown'),
            'timestamp': datetime.now().isoformat(),
            'test_cases': [],
            'summary': {}
        }

        # For this demo, we'll simulate model inference
        # In production, you would load the model and run actual inference
        print(f"Loaded benchmark: {benchmark.get('name', benchmark_name)}")
        print(f"Test cases: {len(benchmark.get('test_cases', []))}")

        test_cases = benchmark.get('test_cases', [])
        total = len(test_cases)
        passed = 0
        failed = 0

        for i, test_case in enumerate(test_cases, 1):
            print(f"\n[{i}/{total}] Running test: {test_case.get('name', f'Test {i}')}")

            # Get expected output
            expected = test_case.get('expected_output', '')

            # Simulate model inference (in production, call actual model)
            # For demo purposes, we'll use the expected output with some variation
            # Convert to JSON string if it's a dict or list
            if isinstance(expected, (dict, list)):
                model_output = json.dumps(expected, indent=2)
            else:
                model_output = expected  # Placeholder - would be model.generate(prompt)

            # Validate output using task class
            if task_class:
                task_config = {'system_prompt': 'You are a helpful coding assistant.'}
                task = task_class(benchmark.get('task', 'test'), task_config)
                validation = task.validate_output(model_output)

                test_result = {
                    'name': test_case.get('name', f'Test {i}'),
                    'input': test_case.get('input', ''),
                    'expected': expected,
                    'actual': model_output,
                    'valid': validation['valid'],
                    'errors': validation['errors'],
                    'warnings': validation['warnings'],
                    'metrics': validation.get('metrics', {})
                }

                if validation['valid']:
                    passed += 1
                    print(f"  ✅ PASS")
                else:
                    failed += 1
                    print(f"  ❌ FAIL: {validation['errors']}")

                result['test_cases'].append(test_result)

        # Compute summary
        result['summary'] = {
            'total': total,
            'passed': passed,
            'failed': failed,
            'pass_rate': passed / total if total > 0 else 0.0
        }

        print(f"\n{'='*80}")
        print(f"Benchmark Complete")
        print(f"{'='*80}")
        print(f"Total: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Pass Rate: {result['summary']['pass_rate']:.1%}")

        self.results.append(result)
        return result

    def save_results(self, output_file: str):
        """
        Save benchmark results to JSON file.

        Args:
            output_file: Path to output file
        """
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)

        print(f"\n✅ Results saved to: {output_path}")

    def get_results(self) -> List[Dict[str, Any]]:
        """Get all benchmark results."""
        return self.results
