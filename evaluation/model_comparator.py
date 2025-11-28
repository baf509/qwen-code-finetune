#!/usr/bin/env python3
"""
Model Comparator

Compare multiple models side-by-side on benchmarks.
"""

import json
from pathlib import Path
from typing import Dict, Any, List
from collections import defaultdict


class ModelComparator:
    """Compare multiple models and generate comparison reports."""

    def __init__(self):
        """Initialize model comparator."""
        self.comparisons = []

    def compare_models(
        self,
        results: List[Dict[str, Any]],
        comparison_name: str = "Model Comparison"
    ) -> Dict[str, Any]:
        """
        Compare multiple model results.

        Args:
            results: List of benchmark results from different models
            comparison_name: Name for this comparison

        Returns:
            Comparison report
        """
        print(f"\n{'='*80}")
        print(f"{comparison_name}")
        print(f"{'='*80}\n")

        comparison = {
            'name': comparison_name,
            'models': [],
            'metrics': {},
            'winner': None,
            'summary': {}
        }

        # Extract model names and metrics
        for result in results:
            model_name = result.get('model', 'Unknown')
            summary = result.get('summary', {})

            comparison['models'].append({
                'name': model_name,
                'pass_rate': summary.get('pass_rate', 0.0),
                'passed': summary.get('passed', 0),
                'failed': summary.get('failed', 0),
                'total': summary.get('total', 0)
            })

        # Determine winner (highest pass rate)
        if comparison['models']:
            winner = max(comparison['models'], key=lambda x: x['pass_rate'])
            comparison['winner'] = winner['name']

        # Print comparison table
        self._print_comparison_table(comparison)

        self.comparisons.append(comparison)
        return comparison

    def _print_comparison_table(self, comparison: Dict[str, Any]):
        """Print a formatted comparison table."""
        models = comparison['models']

        if not models:
            print("No models to compare")
            return

        # Header
        print(f"{'Model':<30} {'Pass Rate':<12} {'Passed':<8} {'Failed':<8} {'Total':<8}")
        print("-" * 80)

        # Rows
        for model in models:
            name = model['name'][:28]
            pass_rate = f"{model['pass_rate']:.1%}"
            passed = model['passed']
            failed = model['failed']
            total = model['total']

            # Highlight winner
            if name == comparison.get('winner'):
                print(f"🏆 {name:<28} {pass_rate:<12} {passed:<8} {failed:<8} {total:<8}")
            else:
                print(f"  {name:<28} {pass_rate:<12} {passed:<8} {failed:<8} {total:<8}")

        print()

    def compare_detailed(
        self,
        results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Detailed comparison including per-test-case analysis.

        Args:
            results: List of benchmark results

        Returns:
            Detailed comparison report
        """
        print(f"\n{'='*80}")
        print("Detailed Test Case Comparison")
        print(f"{'='*80}\n")

        # Group results by test case
        test_case_results = defaultdict(list)

        for result in results:
            model_name = result.get('model', 'Unknown')
            for test_case in result.get('test_cases', []):
                test_name = test_case.get('name', 'Unknown Test')
                test_case_results[test_name].append({
                    'model': model_name,
                    'valid': test_case.get('valid', False),
                    'errors': test_case.get('errors', []),
                    'metrics': test_case.get('metrics', {})
                })

        # Analyze each test case
        detailed = {
            'test_cases': {},
            'model_stats': defaultdict(lambda: {'wins': 0, 'losses': 0, 'ties': 0})
        }

        for test_name, model_results in test_case_results.items():
            # Count how many models passed
            passed_count = sum(1 for r in model_results if r['valid'])
            total_count = len(model_results)

            detailed['test_cases'][test_name] = {
                'passed_models': passed_count,
                'total_models': total_count,
                'difficulty': 'easy' if passed_count == total_count else
                             'hard' if passed_count == 0 else 'medium',
                'results': model_results
            }

            # Determine winner for this test case
            if passed_count > 0:
                for r in model_results:
                    if r['valid']:
                        detailed['model_stats'][r['model']]['wins'] += 1
                    else:
                        detailed['model_stats'][r['model']]['losses'] += 1

        # Print test case difficulty distribution
        difficulty_counts = defaultdict(int)
        for test_data in detailed['test_cases'].values():
            difficulty_counts[test_data['difficulty']] += 1

        print(f"Test Case Difficulty Distribution:")
        print(f"  Easy (all models pass):   {difficulty_counts['easy']}")
        print(f"  Medium (some models pass): {difficulty_counts['medium']}")
        print(f"  Hard (no models pass):     {difficulty_counts['hard']}")
        print()

        # Print model win/loss stats
        print(f"{'Model':<30} {'Wins':<8} {'Losses':<8} {'Win Rate':<12}")
        print("-" * 70)
        for model_name, stats in detailed['model_stats'].items():
            wins = stats['wins']
            losses = stats['losses']
            total = wins + losses
            win_rate = wins / total if total > 0 else 0.0
            print(f"{model_name:<30} {wins:<8} {losses:<8} {win_rate:.1%}")

        return detailed

    def save_comparison(self, output_file: str):
        """
        Save comparison results to JSON file.

        Args:
            output_file: Path to output file
        """
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(self.comparisons, f, indent=2)

        print(f"\n✅ Comparison saved to: {output_path}")

    def get_comparisons(self) -> List[Dict[str, Any]]:
        """Get all comparison results."""
        return self.comparisons
