#!/usr/bin/env python3
"""
Report Generator

Generate HTML and JSON reports from benchmark results.
"""

import json
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime


class ReportGenerator:
    """Generate evaluation reports in multiple formats."""

    def __init__(self, output_dir: str = "reports"):
        """
        Initialize report generator.

        Args:
            output_dir: Directory for report output
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_html_report(
        self,
        results: List[Dict[str, Any]],
        comparison: Dict[str, Any],
        report_name: str = "evaluation_report"
    ) -> str:
        """
        Generate HTML report from results.

        Args:
            results: List of benchmark results
            comparison: Comparison data
            report_name: Name for the report file

        Returns:
            Path to generated HTML file
        """
        html_content = self._create_html_report(results, comparison)

        output_file = self.output_dir / "html" / f"{report_name}.html"
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w') as f:
            f.write(html_content)

        print(f"✅ HTML report generated: {output_file}")
        return str(output_file)

    def _create_html_report(
        self,
        results: List[Dict[str, Any]],
        comparison: Dict[str, Any]
    ) -> str:
        """Create HTML content for the report."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Model Evaluation Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        h1, h2, h3 {{
            color: #333;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .summary-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .card h3 {{
            margin-top: 0;
            color: #667eea;
        }}
        .metric {{
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }}
        th {{
            background: #667eea;
            color: white;
            font-weight: 600;
        }}
        tr:hover {{
            background: #f8f9fa;
        }}
        .pass {{ color: #28a745; font-weight: bold; }}
        .fail {{ color: #dc3545; font-weight: bold; }}
        .winner {{
            background: #fff3cd;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            color: #666;
        }}
        .progress-bar {{
            background: #e9ecef;
            border-radius: 4px;
            height: 20px;
            overflow: hidden;
        }}
        .progress-fill {{
            background: #28a745;
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 12px;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🎯 Model Evaluation Report</h1>
        <p>Generated: {timestamp}</p>
    </div>

"""

        # Summary cards
        html += """    <div class="summary-cards">\n"""

        for result in results:
            model_name = result.get('model', 'Unknown')
            summary = result.get('summary', {})
            pass_rate = summary.get('pass_rate', 0.0)

            html += f"""        <div class="card">
            <h3>{model_name}</h3>
            <div class="metric">{pass_rate:.1%}</div>
            <p>Pass Rate</p>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {pass_rate*100}%">
                    {summary.get('passed', 0)}/{summary.get('total', 0)}
                </div>
            </div>
        </div>\n"""

        html += """    </div>\n\n"""

        # Comparison table
        html += """    <h2>Model Comparison</h2>
    <table>
        <thead>
            <tr>
                <th>Model</th>
                <th>Pass Rate</th>
                <th>Passed</th>
                <th>Failed</th>
                <th>Total</th>
            </tr>
        </thead>
        <tbody>\n"""

        winner = comparison.get('winner')
        for model in comparison.get('models', []):
            is_winner = model['name'] == winner
            row_class = ' class="winner"' if is_winner else ''
            trophy = '🏆 ' if is_winner else ''

            html += f"""            <tr{row_class}>
                <td>{trophy}{model['name']}</td>
                <td>{model['pass_rate']:.1%}</td>
                <td class="pass">{model['passed']}</td>
                <td class="fail">{model['failed']}</td>
                <td>{model['total']}</td>
            </tr>\n"""

        html += """        </tbody>
    </table>\n\n"""

        # Test results per model
        for result in results:
            model_name = result.get('model', 'Unknown')
            test_cases = result.get('test_cases', [])

            html += f"""    <h2>Detailed Results: {model_name}</h2>
    <table>
        <thead>
            <tr>
                <th>Test Case</th>
                <th>Status</th>
                <th>Errors</th>
            </tr>
        </thead>
        <tbody>\n"""

            for test_case in test_cases:
                name = test_case.get('name', 'Unknown')
                valid = test_case.get('valid', False)
                errors = test_case.get('errors', [])

                status = '<span class="pass">✓ PASS</span>' if valid else '<span class="fail">✗ FAIL</span>'
                error_text = '<br>'.join(errors) if errors else '-'

                html += f"""            <tr>
                <td>{name}</td>
                <td>{status}</td>
                <td>{error_text}</td>
            </tr>\n"""

            html += """        </tbody>
    </table>\n\n"""

        # Footer
        html += f"""    <div class="footer">
        <p>Generated by Qwen Code Fine-tuning Framework - Phase 3</p>
        <p>🤖 Powered by Claude Code</p>
    </div>
</body>
</html>"""

        return html

    def generate_json_report(
        self,
        results: List[Dict[str, Any]],
        comparison: Dict[str, Any],
        report_name: str = "evaluation_report"
    ) -> str:
        """
        Generate JSON report.

        Args:
            results: Benchmark results
            comparison: Comparison data
            report_name: Name for the report file

        Returns:
            Path to generated JSON file
        """
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'results': results,
            'comparison': comparison
        }

        output_file = self.output_dir / "json" / f"{report_name}.json"
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w') as f:
            json.dump(report_data, f, indent=2)

        print(f"✅ JSON report generated: {output_file}")
        return str(output_file)

    def generate_markdown_summary(
        self,
        results: List[Dict[str, Any]],
        comparison: Dict[str, Any],
        report_name: str = "evaluation_summary"
    ) -> str:
        """
        Generate Markdown summary.

        Args:
            results: Benchmark results
            comparison: Comparison data
            report_name: Name for the report file

        Returns:
            Path to generated Markdown file
        """
        md_content = f"""# Model Evaluation Summary

**Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Overall Results

| Model | Pass Rate | Passed | Failed | Total |
|-------|-----------|--------|--------|-------|
"""

        for model in comparison.get('models', []):
            is_winner = model['name'] == comparison.get('winner')
            trophy = '🏆 ' if is_winner else ''
            md_content += f"| {trophy}{model['name']} | {model['pass_rate']:.1%} | {model['passed']} | {model['failed']} | {model['total']} |\n"

        md_content += f"\n**Winner**: 🏆 {comparison.get('winner', 'N/A')}\n\n"

        # Add detailed results per model
        for result in results:
            model_name = result.get('model', 'Unknown')
            summary = result.get('summary', {})

            md_content += f"""## {model_name}

- **Pass Rate**: {summary.get('pass_rate', 0.0):.1%}
- **Passed**: {summary.get('passed', 0)}
- **Failed**: {summary.get('failed', 0)}
- **Total**: {summary.get('total', 0)}

"""

        output_file = self.output_dir / f"{report_name}.md"

        with open(output_file, 'w') as f:
            f.write(md_content)

        print(f"✅ Markdown summary generated: {output_file}")
        return str(output_file)
