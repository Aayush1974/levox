"""
Metrics calculation module for the benchmark harness.

This module provides functions to calculate precision, recall, F1-score,
and other evaluation metrics for comparing tool performance.
"""

import json
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import logging

class MetricsCalculator:
    """Calculate various metrics for benchmark results."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def calculate_metrics(self, tool_results: Dict[str, Any], 
                         ground_truth_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Calculate comprehensive metrics for a tool's results.
        
        Args:
            tool_results: Results from a tool scan
            ground_truth_path: Path to ground truth file (optional)
            
        Returns:
            Dictionary containing calculated metrics
        """
        try:
            if ground_truth_path and Path(ground_truth_path).exists():
                return self._calculate_precision_recall(tool_results, ground_truth_path)
            else:
                return self._calculate_basic_metrics(tool_results)
        except Exception as e:
            self.logger.error(f"Metrics calculation failed: {e}")
            return {'error': str(e)}
    
    def _calculate_precision_recall(self, tool_results: Dict[str, Any], 
                                   ground_truth_path: str) -> Dict[str, Any]:
        """Calculate precision, recall, and related metrics using ground truth."""
        try:
            # Load ground truth
            with open(ground_truth_path, 'r') as f:
                ground_truth = json.load(f)
            
            # Extract findings from tool results
            tool_findings = set()
            for scan in tool_results.get('scans', []):
                for finding in scan.get('raw_output', {}).get('findings', []):
                    # Create unique identifier for each finding
                    finding_id = self._create_finding_id(finding)
                    tool_findings.add(finding_id)
            
            # Extract ground truth findings
            gt_findings = set()
            for finding in ground_truth.get('findings', []):
                finding_id = self._create_finding_id(finding)
                gt_findings.add(finding_id)
            
            # Calculate metrics
            true_positives = len(tool_findings.intersection(gt_findings))
            false_positives = len(tool_findings - gt_findings)
            false_negatives = len(gt_findings - tool_findings)
            
            # Calculate precision, recall, F1
            precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
            recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
            f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            
            # Calculate additional metrics
            false_positive_rate = false_positives / (false_positives + (len(gt_findings) - true_positives)) if (false_positives + (len(gt_findings) - true_positives)) > 0 else 0
            false_negative_rate = false_negatives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
            
            return {
                'precision': round(precision, 4),
                'recall': round(recall, 4),
                'f1_score': round(f1_score, 4),
                'false_positive_rate': round(false_positive_rate, 4),
                'false_negative_rate': round(false_negative_rate, 4),
                'true_positives': true_positives,
                'false_positives': false_positives,
                'false_negatives': false_negatives,
                'total_ground_truth': len(gt_findings),
                'total_detected': len(tool_findings),
                'metrics_type': 'ground_truth_based'
            }
            
        except Exception as e:
            self.logger.error(f"Precision/recall calculation failed: {e}")
            return {'error': str(e)}
    
    def _calculate_basic_metrics(self, tool_results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate basic metrics when ground truth is not available."""
        try:
            total_findings = tool_results.get('total_findings', 0)
            total_time = tool_results.get('total_time', 0)
            total_memory = tool_results.get('total_memory', 0)
            setup_time = tool_results.get('setup_time', 0)
            
            # Calculate efficiency metrics
            findings_per_second = total_findings / total_time if total_time > 0 else 0
            memory_per_finding = total_memory / total_findings if total_findings > 0 else 0
            
            # Calculate language diversity
            languages = tool_results.get('languages_detected', [])
            language_diversity = len(languages)
            
            return {
                'total_findings': total_findings,
                'total_time': round(total_time, 2),
                'total_memory': round(total_memory, 2),
                'setup_time': round(setup_time, 2),
                'findings_per_second': round(findings_per_second, 2),
                'memory_per_finding': round(memory_per_finding, 2),
                'language_diversity': language_diversity,
                'languages_detected': languages,
                'metrics_type': 'basic'
            }
            
        except Exception as e:
            self.logger.error(f"Basic metrics calculation failed: {e}")
            return {'error': str(e)}
    
    def _create_finding_id(self, finding: Dict[str, Any]) -> str:
        """Create a unique identifier for a finding."""
        try:
            # Use file, line, and type to create unique ID
            file_path = finding.get('file', '')
            line = finding.get('line', 0)
            finding_type = finding.get('type', '')
            message = finding.get('message', '')
            
            # Create hash-like identifier
            return f"{file_path}:{line}:{finding_type}:{hash(message) % 10000}"
        except:
            # Fallback to string representation
            return str(finding)
    
    def compare_tools(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare multiple tools and generate comparative metrics.
        
        Args:
            all_results: Results from all tools
            
        Returns:
            Dictionary containing comparative analysis
        """
        try:
            comparison = {
                'tool_rankings': {},
                'performance_analysis': {},
                'findings_analysis': {},
                'language_support': {}
            }
            
            # Tool rankings by different metrics
            tools = list(all_results.keys())
            
            # Performance rankings
            performance_metrics = {}
            for tool_name, results in all_results.items():
                if 'error' not in results:
                    performance_metrics[tool_name] = {
                        'total_time': results.get('total_time', float('inf')),
                        'total_memory': results.get('total_memory', float('inf')),
                        'total_findings': results.get('total_findings', 0),
                        'setup_time': results.get('setup_time', float('inf'))
                    }
            
            # Sort by different metrics
            for metric in ['total_time', 'total_memory', 'total_findings', 'setup_time']:
                sorted_tools = sorted(performance_metrics.items(), 
                                    key=lambda x: x[1][metric])
                comparison['tool_rankings'][metric] = [tool for tool, _ in sorted_tools]
            
            # Performance analysis
            if performance_metrics:
                times = [data['total_time'] for data in performance_metrics.values()]
                memories = [data['total_memory'] for data in performance_metrics.values()]
                findings = [data['total_findings'] for data in performance_metrics.values()]
                
                comparison['performance_analysis'] = {
                    'fastest_tool': min(performance_metrics.items(), key=lambda x: x[1]['total_time'])[0],
                    'slowest_tool': max(performance_metrics.items(), key=lambda x: x[1]['total_time'])[0],
                    'most_memory_efficient': min(performance_metrics.items(), key=lambda x: x[1]['total_memory'])[0],
                    'most_findings': max(performance_metrics.items(), key=lambda x: x[1]['total_findings'])[0],
                    'average_time': sum(times) / len(times),
                    'average_memory': sum(memories) / len(memories),
                    'average_findings': sum(findings) / len(findings)
                }
            
            # Language support analysis
            language_support = {}
            for tool_name, results in all_results.items():
                if 'error' not in results:
                    languages = results.get('languages_detected', [])
                    language_support[tool_name] = {
                        'languages': languages,
                        'count': len(languages)
                    }
            
            comparison['language_support'] = language_support
            
            return comparison
            
        except Exception as e:
            self.logger.error(f"Tool comparison failed: {e}")
            return {'error': str(e)}
    
    def generate_summary_stats(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics for all tools."""
        try:
            summary = {
                'total_tools': len(all_results),
                'successful_tools': 0,
                'failed_tools': 0,
                'total_findings_across_tools': 0,
                'total_time_across_tools': 0,
                'total_memory_across_tools': 0,
                'language_coverage': set(),
                'error_summary': {}
            }
            
            for tool_name, results in all_results.items():
                if 'error' in results:
                    summary['failed_tools'] += 1
                    summary['error_summary'][tool_name] = results['error']
                else:
                    summary['successful_tools'] += 1
                    summary['total_findings_across_tools'] += results.get('total_findings', 0)
                    summary['total_time_across_tools'] += results.get('total_time', 0)
                    summary['total_memory_across_tools'] += results.get('total_memory', 0)
                    
                    # Collect all languages
                    languages = results.get('languages_detected', [])
                    summary['language_coverage'].update(languages)
            
            # Convert set to list for JSON serialization
            summary['language_coverage'] = list(summary['language_coverage'])
            
            # Calculate averages
            if summary['successful_tools'] > 0:
                summary['average_findings_per_tool'] = summary['total_findings_across_tools'] / summary['successful_tools']
                summary['average_time_per_tool'] = summary['total_time_across_tools'] / summary['successful_tools']
                summary['average_memory_per_tool'] = summary['total_memory_across_tools'] / summary['successful_tools']
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Summary generation failed: {e}")
            return {'error': str(e)}
