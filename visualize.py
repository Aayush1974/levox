"""
Visualization module for the benchmark harness.

This module generates HTML reports, charts, and visualizations
for benchmark results using matplotlib and HTML templates.
"""

import json
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from typing import Dict, Any, List, Optional
from pathlib import Path
import logging
import base64
import io

class BenchmarkVisualizer:
    """Generate visualizations and reports for benchmark results."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # Set matplotlib style for better-looking charts
        plt.style.use('default')
        plt.rcParams['figure.figsize'] = (10, 6)
        plt.rcParams['font.size'] = 10
    
    def generate_html_report(self, results: Dict[str, Any], output_path: Path):
        """Generate a comprehensive HTML report with charts and tables."""
        try:
            # Generate charts
            charts_html = self._generate_charts_html(results)
            
            # Generate HTML report
            html_content = self._generate_html_template(results, charts_html)
            
            # Save HTML file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.info(f"HTML report generated: {output_path}")
            
        except Exception as e:
            self.logger.error(f"HTML report generation failed: {e}")
            raise
    
    def _generate_charts_html(self, results: Dict[str, Any]) -> str:
        """Generate HTML for embedded charts."""
        charts_html = ""
        
        try:
            # Performance comparison chart
            perf_chart = self._create_performance_chart(results)
            if perf_chart:
                charts_html += f'<div class="chart-container"><h3>Performance Comparison</h3>{perf_chart}</div>'
            
            # Memory usage chart
            memory_chart = self._create_memory_chart(results)
            if memory_chart:
                charts_html += f'<div class="chart-container"><h3>Memory Usage Comparison</h3>{memory_chart}</div>'
            
            # Findings comparison chart
            findings_chart = self._create_findings_chart(results)
            if findings_chart:
                charts_html += f'<div class="chart-container"><h3>Findings Comparison</h3>{findings_chart}</div>'
            
            # Language support chart
            lang_chart = self._create_language_chart(results)
            if lang_chart:
                charts_html += f'<div class="chart-container"><h3>Language Support</h3>{lang_chart}</div>'
            
            # Precision vs Recall heatmap (if available)
            if self._has_precision_recall_data(results):
                pr_chart = self._create_precision_recall_chart(results)
                if pr_chart:
                    charts_html += f'<div class="chart-container"><h3>Precision vs Recall</h3>{pr_chart}</div>'
            
        except Exception as e:
            self.logger.error(f"Chart generation failed: {e}")
            charts_html = f'<p class="error">Chart generation failed: {e}</p>'
        
        return charts_html
    
    def _create_performance_chart(self, results: Dict[str, Any]) -> Optional[str]:
        """Create performance comparison chart."""
        try:
            # Filter out tools with errors
            valid_results = {k: v for k, v in results.items() if 'error' not in v}
            if not valid_results:
                return None
            
            tools = list(valid_results.keys())
            times = [valid_results[tool].get('total_time', 0) for tool in tools]
            
            # Create chart
            fig, ax = plt.subplots(figsize=(10, 6))
            bars = ax.bar(tools, times, color='skyblue', alpha=0.7)
            
            # Customize chart
            ax.set_title('Scan Time Comparison (seconds)', fontsize=14, fontweight='bold')
            ax.set_xlabel('Tools')
            ax.set_ylabel('Total Time (seconds)')
            ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, time_val in zip(bars, times):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{time_val:.2f}s', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Convert to base64 for HTML embedding
            return self._chart_to_html(fig)
            
        except Exception as e:
            self.logger.error(f"Performance chart creation failed: {e}")
            return None
    
    def _create_memory_chart(self, results: Dict[str, Any]) -> Optional[str]:
        """Create memory usage comparison chart."""
        try:
            # Filter out tools with errors
            valid_results = {k: v for k, v in results.items() if 'error' not in v}
            if not valid_results:
                return None
            
            tools = list(valid_results.keys())
            memories = [valid_results[tool].get('total_memory', 0) for tool in tools]
            
            # Create chart
            fig, ax = plt.subplots(figsize=(10, 6))
            bars = ax.bar(tools, memories, color='lightcoral', alpha=0.7)
            
            # Customize chart
            ax.set_title('Memory Usage Comparison (MB)', fontsize=14, fontweight='bold')
            ax.set_xlabel('Tools')
            ax.set_ylabel('Memory Usage (MB)')
            ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, mem_val in zip(bars, memories):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{mem_val:.2f}MB', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Convert to base64 for HTML embedding
            return self._chart_to_html(fig)
            
        except Exception as e:
            self.logger.error(f"Memory chart creation failed: {e}")
            return None
    
    def _create_findings_chart(self, results: Dict[str, Any]) -> Optional[str]:
        """Create findings comparison chart."""
        try:
            # Filter out tools with errors
            valid_results = {k: v for k, v in results.items() if 'error' not in v}
            if not valid_results:
                return None
            
            tools = list(valid_results.keys())
            findings = [valid_results[tool].get('total_findings', 0) for tool in tools]
            
            # Create chart
            fig, ax = plt.subplots(figsize=(10, 6))
            bars = ax.bar(tools, findings, color='lightgreen', alpha=0.7)
            
            # Customize chart
            ax.set_title('Total Findings Comparison', fontsize=14, fontweight='bold')
            ax.set_xlabel('Tools')
            ax.set_ylabel('Number of Findings')
            ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, finding_count in zip(bars, findings):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       str(finding_count), ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Convert to base64 for HTML embedding
            return self._chart_to_html(fig)
            
        except Exception as e:
            self.logger.error(f"Findings chart creation failed: {e}")
            return None
    
    def _create_language_chart(self, results: Dict[str, Any]) -> Optional[str]:
        """Create language support comparison chart."""
        try:
            # Filter out tools with errors
            valid_results = {k: v for k, v in results.items() if 'error' not in v}
            if not valid_results:
                return None
            
            tools = list(valid_results.keys())
            language_counts = [len(valid_results[tool].get('languages_detected', [])) for tool in tools]
            
            # Create chart
            fig, ax = plt.subplots(figsize=(10, 6))
            bars = ax.bar(tools, language_counts, color='gold', alpha=0.7)
            
            # Customize chart
            ax.set_title('Language Support Comparison', fontsize=14, fontweight='bold')
            ax.set_xlabel('Tools')
            ax.set_ylabel('Number of Languages Supported')
            ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, lang_count in zip(bars, language_counts):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       str(lang_count), ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Convert to base64 for HTML embedding
            return self._chart_to_html(fig)
            
        except Exception as e:
            self.logger.error(f"Language chart creation failed: {e}")
            return None
    
    def _create_precision_recall_chart(self, results: Dict[str, Any]) -> Optional[str]:
        """Create precision vs recall scatter plot."""
        try:
            # Filter out tools with errors and get precision/recall data
            valid_results = {}
            for tool_name, tool_data in results.items():
                if 'error' not in tool_data and 'metrics' in tool_data:
                    metrics = tool_data['metrics']
                    if 'precision' in metrics and 'recall' in metrics:
                        valid_results[tool_name] = {
                            'precision': metrics['precision'],
                            'recall': metrics['recall']
                        }
            
            if not valid_results:
                return None
            
            tools = list(valid_results.keys())
            precisions = [valid_results[tool]['precision'] for tool in tools]
            recalls = [valid_results[tool]['recall'] for tool in tools]
            
            # Create scatter plot
            fig, ax = plt.subplots(figsize=(10, 8))
            scatter = ax.scatter(recalls, precisions, s=100, alpha=0.7, c=range(len(tools)), cmap='viridis')
            
            # Add tool labels
            for i, tool in enumerate(tools):
                ax.annotate(tool, (recalls[i], precisions[i]), xytext=(5, 5), textcoords='offset points')
            
            # Customize chart
            ax.set_title('Precision vs Recall Comparison', fontsize=14, fontweight='bold')
            ax.set_xlabel('Recall')
            ax.set_ylabel('Precision')
            ax.grid(True, alpha=0.3)
            
            # Set axis limits
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            
            # Add diagonal line for reference
            ax.plot([0, 1], [0, 1], 'k--', alpha=0.5, label='Random Classifier')
            ax.legend()
            
            plt.tight_layout()
            
            # Convert to base64 for HTML embedding
            return self._chart_to_html(fig)
            
        except Exception as e:
            self.logger.error(f"Precision/recall chart creation failed: {e}")
            return None
    
    def _chart_to_html(self, fig: plt.Figure) -> str:
        """Convert matplotlib figure to HTML img tag."""
        try:
            # Save figure to bytes buffer
            buf = io.BytesIO()
            fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            
            # Convert to base64
            img_data = base64.b64encode(buf.getvalue()).decode()
            
            # Close figure to free memory
            plt.close(fig)
            
            # Return HTML img tag
            return f'<img src="data:image/png;base64,{img_data}" alt="Chart" style="max-width:100%; height:auto;">'
            
        except Exception as e:
            self.logger.error(f"Chart to HTML conversion failed: {e}")
            return f'<p class="error">Chart generation failed: {e}</p>'
    
    def _has_precision_recall_data(self, results: Dict[str, Any]) -> bool:
        """Check if any tools have precision/recall data."""
        for tool_data in results.values():
            if 'error' not in tool_data and 'metrics' in tool_data:
                metrics = tool_data['metrics']
                if 'precision' in metrics and 'recall' in metrics:
                    return True
        return False
    
    def _generate_html_template(self, results: Dict[str, Any], charts_html: str) -> str:
        """Generate the complete HTML template."""
        # Create results table
        results_table = self._generate_results_table(results)
        
        # Create summary statistics
        summary_stats = self._generate_summary_stats(results)
        
        html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Fortallix Benchmark Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            text-align: center;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            border-left: 4px solid #3498db;
            padding-left: 15px;
            margin-top: 30px;
        }}
        h3 {{
            color: #2c3e50;
            margin-top: 25px;
        }}
        .chart-container {{
            margin: 30px 0;
            padding: 20px;
            border: 1px solid #ddd;
            border-radius: 8px;
            background: #fafafa;
        }}
        .results-table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: white;
        }}
        .results-table th, .results-table td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        .results-table th {{
            background-color: #3498db;
            color: white;
            font-weight: bold;
        }}
        .results-table tr:nth-child(even) {{
            background-color: #f2f2f2;
        }}
        .summary-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: #ecf0f1;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #3498db;
        }}
        .stat-value {{
            font-size: 2em;
            font-weight: bold;
            color: #2c3e50;
        }}
        .stat-label {{
            color: #7f8c8d;
            margin-top: 5px;
        }}
        .error {{
            color: #e74c3c;
            background: #fdf2f2;
            padding: 10px;
            border-radius: 5px;
            border-left: 4px solid #e74c3c;
        }}
        .success {{
            color: #27ae60;
            background: #f0f9f0;
            padding: 10px;
            border-radius: 5px;
            border-left: 4px solid #27ae60;
        }}
        .timestamp {{
            text-align: center;
            color: #7f8c8d;
            font-style: italic;
            margin-top: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔒 Levox Benchmark Report</h1>
        <p class="timestamp">Generated on: {self._get_timestamp()}</p>
        
        <h2>📊 Summary Statistics</h2>
        {summary_stats}
        
        <h2>📋 Results Table</h2>
        {results_table}
        
        <h2>📈 Performance Charts</h2>
        {charts_html}
        
        <div class="timestamp">
            <p>This report was generated by the Levox Benchmark Harness</p>
            <p>For more information, visit the Levox project documentation</p>
        </div>
    </div>
</body>
</html>
        """
        
        return html_template
    
    def _generate_results_table(self, results: Dict[str, Any]) -> str:
        """Generate HTML table for results."""
        try:
            table_html = """
            <table class="results-table">
                <thead>
                    <tr>
                        <th>Tool</th>
                        <th>Total Time (s)</th>
                        <th>Memory (MB)</th>
                        <th>Findings</th>
                        <th>Setup Time (s)</th>
                        <th>Languages</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
            """
            
            for tool_name, tool_data in results.items():
                if 'error' in tool_data:
                    # Tool failed
                    table_html += f"""
                    <tr>
                        <td><strong>{tool_name}</strong></td>
                        <td colspan="5" class="error">{tool_data['error']}</td>
                        <td><span class="error">❌ Failed</span></td>
                    </tr>
                    """
                else:
                    # Tool succeeded
                    total_time = tool_data.get('total_time', 0)
                    total_memory = tool_data.get('total_memory', 0)
                    total_findings = tool_data.get('total_findings', 0)
                    setup_time = tool_data.get('setup_time', 0)
                    languages = ', '.join(tool_data.get('languages_detected', []))
                    
                    table_html += f"""
                    <tr>
                        <td><strong>{tool_name}</strong></td>
                        <td>{total_time:.2f}</td>
                        <td>{total_memory:.2f}</td>
                        <td>{total_findings}</td>
                        <td>{setup_time:.2f}</td>
                        <td>{languages}</td>
                        <td><span class="success">✅ Success</span></td>
                    </tr>
                    """
            
            table_html += """
                </tbody>
            </table>
            """
            
            return table_html
            
        except Exception as e:
            self.logger.error(f"Results table generation failed: {e}")
            return f'<p class="error">Table generation failed: {e}</p>'
    
    def _generate_summary_stats(self, results: Dict[str, Any]) -> str:
        """Generate summary statistics cards."""
        try:
            # Calculate summary stats
            total_tools = len(results)
            successful_tools = sum(1 for r in results.values() if 'error' not in r)
            failed_tools = total_tools - successful_tools
            
            total_findings = sum(r.get('total_findings', 0) for r in results.values() if 'error' not in r)
            total_time = sum(r.get('total_time', 0) for r in results.values() if 'error' not in r)
            
            # Get all unique languages
            all_languages = set()
            for r in results.values():
                if 'error' not in r:
                    all_languages.update(r.get('languages_detected', []))
            
            summary_html = f"""
            <div class="summary-stats">
                <div class="stat-card">
                    <div class="stat-value">{total_tools}</div>
                    <div class="stat-label">Total Tools</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{successful_tools}</div>
                    <div class="stat-label">Successful Scans</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{failed_tools}</div>
                    <div class="stat-label">Failed Scans</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{total_findings}</div>
                    <div class="stat-label">Total Findings</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{total_time:.1f}s</div>
                    <div class="stat-label">Total Time</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{len(all_languages)}</div>
                    <div class="stat-label">Languages Detected</div>
                </div>
            </div>
            """
            
            return summary_html
            
        except Exception as e:
            self.logger.error(f"Summary stats generation failed: {e}")
            return f'<p class="error">Summary generation failed: {e}</p>'
    
    def _get_timestamp(self) -> str:
        """Get current timestamp for report."""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
