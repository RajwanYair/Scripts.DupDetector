"""
Smart Report Generator
Enhanced reporting with ML insights and recommendations

Generates comprehensive reports with:
- Quality scores
- Recommendations with confidence
- Content type analysis
- Visual statistics
- Actionable insights

Author: Duplicate Detector Team
Version: 3.2.0
"""

import json
from datetime import datetime
from io import StringIO
from pathlib import Path
from typing import Dict, List, Optional

try:
    from ml_duplicate_finder import MLDuplicateGroup, MLScanResult
    from ml_recommender import RecommendationAction

    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False


class SmartReportGenerator:
    """Generate intelligent reports with ML insights."""

    def __init__(self):
        """Initialize report generator."""
        self.available = ML_AVAILABLE

    def generate_html_report(self, result: "MLScanResult", output_path: Path) -> bool:
        """
        Generate beautiful HTML report with ML insights.

        Args:
            result: ML scan result
            output_path: Output file path

        Returns:
            True if successful
        """
        if not self.available:
            return False

        try:
            html = self._generate_html(result)
            output_path.write_text(html, encoding="utf-8")
            return True
        except Exception as e:
            print(f"Error generating HTML report: {e}")
            return False

    def _generate_html(self, result: "MLScanResult") -> str:
        """Generate HTML content."""
        html = StringIO()

        # HTML header
        html.write(
            """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ML Duplicate Scan Report</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
        h2 { color: #34495e; margin-top: 30px; }
        .summary {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin: 20px 0;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        .summary-item {
            background: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            text-align: center;
        }
        .summary-value {
            font-size: 2em;
            font-weight: bold;
            color: #3498db;
        }
        .summary-label {
            color: #7f8c8d;
            font-size: 0.9em;
        }
        .duplicate-group {
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
            border-left: 4px solid #3498db;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        .group-header {
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
        }
        .file-item {
            padding: 8px;
            margin: 5px 0;
            background: #f8f9fa;
            border-radius: 3px;
        }
        .recommendation {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 0.85em;
            font-weight: bold;
            margin-left: 10px;
        }
        .keep { background: #2ecc71; color: white; }
        .delete { background: #e74c3c; color: white; }
        .archive { background: #f39c12; color: white; }
        .review { background: #95a5a6; color: white; }
        .confidence { color: #7f8c8d; font-size: 0.85em; margin-left: 5px; }
        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #3498db;
            color: white;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #7f8c8d;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
"""
        )

        # Report header
        html.write(
            f"""
    <h1>🤖 ML Duplicate Scan Report</h1>
    <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <p><strong>Scan Duration:</strong> {result.scan_duration:.2f} seconds</p>
"""
        )

        # Summary section
        html.write(
            """
    <div class="summary">
        <h2>📊 Summary</h2>
        <div class="summary-grid">
"""
        )

        html.write(
            f"""
            <div class="summary-item">
                <div class="summary-value">{result.total_files_scanned}</div>
                <div class="summary-label">Files Scanned</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{len(result.exact_duplicates)}</div>
                <div class="summary-label">Exact Duplicates</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{len(result.similar_duplicates)}</div>
                <div class="summary-label">Similar Duplicates</div>
            </div>
            <div class="summary-item">
                <div class="summary-value">{result.potential_space_saved / (1024*1024):.1f} MB</div>
                <div class="summary-label">Space Savings</div>
            </div>
"""
        )

        html.write(
            """
        </div>
    </div>
"""
        )

        # Content types
        if result.content_type_stats:
            html.write(
                """
    <div class="summary">
        <h2>📁 Content Types</h2>
        <table>
            <tr><th>Type</th><th>Count</th></tr>
"""
            )
            for ctype, count in sorted(
                result.content_type_stats.items(), key=lambda x: x[1], reverse=True
            ):
                html.write(f"            <tr><td>{ctype}</td><td>{count}</td></tr>\n")

            html.write(
                """
        </table>
    </div>
"""
            )

        # Recommendations
        if result.recommendations_summary:
            html.write(
                """
    <div class="summary">
        <h2>💡 Recommendations</h2>
        <table>
            <tr><th>Action</th><th>Count</th></tr>
"""
            )
            for action, count in sorted(result.recommendations_summary.items()):
                html.write(f"            <tr><td>{action}</td><td>{count}</td></tr>\n")

            html.write(
                """
        </table>
    </div>
"""
            )

        # Duplicate groups
        all_groups = result.exact_duplicates + result.similar_duplicates
        if all_groups:
            html.write(
                """
    <h2>📁 Duplicate Groups</h2>
"""
            )

            for i, group in enumerate(all_groups[:20], 1):  # Show first 20
                group_type = (
                    "Exact Match"
                    if group.is_exact
                    else f"Similar ({group.similarity_score:.1%})"
                )

                html.write(
                    f"""
    <div class="duplicate-group">
        <div class="group-header">Group {i} - {group_type} - {len(group.files)} files</div>
"""
                )

                if group.content_type:
                    html.write(
                        f"        <p><strong>Type:</strong> {group.content_type.value}</p>\n"
                    )

                for file_path in group.files:
                    html.write(f'        <div class="file-item">📄 {file_path.name}\n')

                    if file_path in group.recommendations:
                        rec = group.recommendations[file_path]
                        action_class = rec.action.value.replace("_", "-")
                        html.write(
                            f'            <span class="recommendation {action_class}">{rec.action.value.upper()}</span>\n'
                        )
                        html.write(
                            f'            <span class="confidence">{rec.confidence:.0%} confidence</span>\n'
                        )

                    html.write("        </div>\n")

                html.write("    </div>\n")

        # Footer
        html.write(
            """
    <div class="footer">
        <p>Generated by Duplicate Detector v3.2.0</p>
        <p>Powered by AI/ML Intelligence (Sprint 2)</p>
    </div>
</body>
</html>
"""
        )

        return html.getvalue()

    def generate_json_report(self, result: "MLScanResult", output_path: Path) -> bool:
        """Generate detailed JSON report."""
        if not self.available:
            return False

        try:
            data = {
                "report_generated": datetime.now().isoformat(),
                "version": "3.2.0",
                **result.to_dict(),
            }

            output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            return True
        except Exception as e:
            print(f"Error generating JSON report: {e}")
            return False


if __name__ == "__main__":
    print("=" * 60)
    print("Smart Report Generator - Enhanced Reporting")
    print("=" * 60)
    print("\n✨ Features:")
    print("  • Beautiful HTML reports with ML insights")
    print("  • Quality scores and recommendations")
    print("  • Content type analysis")
    print("  • Visual statistics")
    print("  • Actionable insights")
    print("\n📊 Report Types:")
    print("  • HTML - Interactive visual report")
    print("  • JSON - Detailed structured data")
    print("=" * 60)
