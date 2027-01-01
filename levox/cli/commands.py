"""
Fortallix CLI Commands

This module defines the Click-based CLI commands with clean separation of concerns.
Each command delegates to appropriate services and uses the output manager for display.
"""

import click
import sys
from pathlib import Path
from typing import Optional, List
import json 

from .services import ScanService, ReportService, StatusService
from .services import (
    EXIT_SUCCESS,
    EXIT_VIOLATIONS_FOUND,
    EXIT_RUNTIME_ERROR,
    EXIT_CONFIG_ERROR,
)
from .output import OutputManager
from ..core.config import Config, load_default_config
from ..core.exceptions import LevoxException, ConfigurationError

# Global services (initialized in main)
scan_service: Optional[ScanService] = None
report_service: Optional[ReportService] = None
status_service: Optional[StatusService] = None
output_manager: Optional[OutputManager] = None

def initialize_services(config: Config):
    """Initialize global services with configuration."""
    global scan_service, report_service, status_service, output_manager
    
    output_manager = OutputManager(config)
    scan_service = ScanService(config, output_manager)
    report_service = ReportService(config, output_manager)
    status_service = StatusService(config, output_manager)

def print_version(ctx, param, value):
    """Print version information and exit."""
    if not value or ctx.resilient_parsing:
        return
    
    from rich.console import Console
    from rich.text import Text
    from rich.align import Align
    
    console = Console()
    
    version_text = Text("Fortallix v0.9.0", style="bold blue")
    subtitle = Text("Enterprise PII/GDPR Detection Tool", style="cyan")
    beta_tag = Text("Beta Ready", style="yellow")
    
    console.print(Align.center(version_text))
    console.print(Align.center(subtitle))
    console.print(Align.center(beta_tag))
    ctx.exit()

@click.group()
@click.option('--version', is_flag=True, callback=print_version, 
              expose_value=False, is_eager=True, help='Show version and exit.')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output and detailed logging.')
@click.option('--quiet', '-q', is_flag=True, help='Suppress all output except errors.')
@click.option('--config', '-c', type=click.Path(exists=True), help='Path to configuration file.')
@click.option('--debug', is_flag=True, help='Enable debug mode with detailed internal information.')
@click.pass_context
def cli(ctx, verbose, quiet, config, debug):
    """
    Fortallix - Enterprise PII/GDPR Detection CLI
    
    Detect Personally Identifiable Information (PII) and ensure GDPR compliance
    in your codebase with our 7-stage detection architecture.
    
    Features:
    • Multi-language AST analysis with Tree-Sitter
    • Context-aware detection with 85%+ false positive reduction
    • Control Flow Graph (CFG) analysis for complex PII flows
    • Configurable file discovery and scanning
    • Professional reporting in JSON, HTML, and PDF formats
    • Enterprise-grade performance and scalability
    
    Detection Pipeline:
    • STAGE 1: Regex Detection (Basic)
    • STAGE 2: AST Analysis (Premium+)
    • STAGE 3: Context Analysis (Premium+)
    • STAGE 4: Dataflow Analysis (Enterprise)
    • STAGE 5: CFG Analysis (Premium+)
    • STAGE 6: ML Filtering (Enterprise)
    • STAGE 7: GDPR Compliance (Premium+)
    
    Quick Start:
    • Scan current directory: fortallix scan
    • Scan with CFG analysis: fortallix scan --cfg
    • Scan specific path: fortallix scan /path/to/code
    • Generate reports: fortallix scan --report json html
    • Show capabilities: fortallix status
    • Get help: fortallix <command> --help
    """
    
    # Ensure context object exists
    ctx.ensure_object(dict)
    
    # Set up configuration
    try:
        if config:
            config_obj = Config.from_file(config)
        else:
            config_obj = load_default_config()
        
        # Override config with CLI flags
        if verbose:
            config_obj.log_level = "DEBUG"
        if quiet:
            config_obj.log_level = "ERROR"
        if debug:
            config_obj.debug_mode = True
            
        # Initialize services
        initialize_services(config_obj)
        
        # Store config in context
        ctx.obj['config'] = config_obj
        
    except Exception as e:
        click.echo(f"Configuration error: {e}", err=True)
        ctx.exit(1)

@cli.command()
@click.argument('path', type=str, default='.')
@click.option('--license-tier', type=click.Choice(['standard', 'premium', 'enterprise']), 
              default='enterprise', help='License tier (affects available detection levels)')
@click.option('--format', 'output_format', type=click.Choice(['summary', 'table', 'json', 'sarif']),
              default='summary', help='Output format for terminal display')
@click.option('--output', '-o', type=click.Path(), help='Output file for results (JSON format)')
@click.option('--max-file-size-mb', type=int, help='Maximum file size to scan in MB')
@click.option('--exclude-patterns', multiple=True, help='File patterns to exclude (glob patterns)')
@click.option('--scan-optional/--no-scan-optional', is_flag=True, default=False, 
              help='Include optional file types (.txt, .md) in addition to source code')
@click.option('--allow-fallback-parsing', is_flag=True, default=True, 
              help='Allow fallback parsing when Tree-Sitter unavailable')
@click.option('--require-full-ast', is_flag=True, 
              help='Require full AST parsing (fail if Tree-Sitter unavailable)')
@click.option('--cfg', '--deep-scan', is_flag=True, 
              help='Enable Control Flow Graph (CFG) analysis for complex PII detection')
@click.option('--cfg-confidence', type=float, default=0.6, 
              help='Minimum confidence threshold to trigger CFG analysis (default: 0.6)')
@click.option('--report', 'report_formats', type=click.Choice(['json', 'html', 'pdf']), multiple=True, 
              help='Generate reports in specific formats (only when explicitly requested)')
@click.option('--verbosity', type=click.Choice(['summary', 'verbose', 'debug']), default='summary',
              help='Output verbosity level')
@click.option('--telemetry', is_flag=True, help='Show detailed capability and performance information')
@click.option('--secret-verify/--no-secret-verify', is_flag=True, default=True,
              help='Validate detected secrets with provider APIs (e.g., AWS STS)')
@click.pass_context
def scan(ctx, path, license_tier, output_format, output, max_file_size_mb, 
         exclude_patterns, scan_optional, allow_fallback_parsing, require_full_ast, 
         cfg, cfg_confidence, report_formats, verbosity, telemetry, secret_verify):
    """
    Scan files/directories for PII violations and GDPR compliance issues.
    
    This command performs a comprehensive security scan using our 7-stage detection
    pipeline including regex patterns, AST analysis, context analysis, dataflow analysis,
    CFG analysis, ML filtering, and GDPR compliance checking.
    
    CFG Analysis (--cfg) provides deep scanning for complex PII flows through control
    structures that previous stages may miss. Requires Premium+ license tier.
    
    Reports are only generated when explicitly requested with --report flags.
    """
    
    if not scan_service:
        click.echo("Error: Services not initialized", err=True)
        ctx.exit(1)
    
    try:
        # Validate and normalize path
        scan_path = Path(path).resolve()
        if not scan_path.exists():
            click.echo(f"Error: Path does not exist: {scan_path}", err=True)
            ctx.exit(1)
        
        # Prepare scan options
        scan_options = {
            'license_tier': license_tier,
            'output_format': output_format,
            'output_file': output,
            'max_file_size_mb': max_file_size_mb,
            'exclude_patterns': list(exclude_patterns) if exclude_patterns else None,
            'scan_optional': scan_optional,
            'allow_fallback_parsing': allow_fallback_parsing,
            'require_full_ast': require_full_ast,
            'cfg_enabled': cfg,
            'cfg_confidence': cfg_confidence,
            'report_formats': list(report_formats) if report_formats else None,
            'verbosity': verbosity,
            'telemetry': telemetry,
            'secret_verify': secret_verify,
            'scan_path': str(scan_path)  # Add scan path for result saving
        }
        
        # Execute scan
        exit_code = scan_service.execute_scan(str(scan_path), scan_options)

        # Provide clear exit messaging before exiting
        try:
            if exit_code == EXIT_SUCCESS:
                click.echo("Completed successfully (exit code 0).")
            elif exit_code == EXIT_VIOLATIONS_FOUND:
                click.echo("Violations found (exit code 1).")
            elif exit_code == EXIT_CONFIG_ERROR:
                click.echo("Configuration error (exit code 3).")
            elif exit_code == EXIT_RUNTIME_ERROR:
                click.echo("Runtime error (exit code 2).")
            else:
                click.echo(f"Exited with code {exit_code}.")
        finally:
            ctx.exit(exit_code)
        
    except SystemExit:
        # Re-raise SystemExit to allow Click to handle it properly
        raise
    except Exception:
        if ctx.obj.get('config', {}).get('debug_mode'):
            import traceback
            click.echo(traceback.format_exc(), err=True)
        ctx.exit(1)

@cli.command()
@click.argument('results_file', type=click.Path(exists=True), required=False)
@click.option('--format', 'output_format', type=click.Choice(['json', 'html', 'pdf', 'sarif']),
              default='json', help='Report format')
@click.option('--output', '-o', type=click.Path(), help='Output file for report')
@click.option('--template', type=click.Path(exists=True), help='Custom report template file')
@click.option('--include-metadata', is_flag=True, help='Include detailed metadata in report')
@click.option('--latest', is_flag=True, help='Generate report from latest scan results')
@click.option('--list', 'list_results', is_flag=True, help='List available scan results for reporting')
@click.pass_context
def report(ctx, results_file, output_format, output, template, include_metadata, latest, list_results):
    """
    Generate detailed reports from previous scan results.
    
    This command creates professional reports in various formats from saved scan results.
    Reports are only generated when this command is explicitly run.
    
    Examples:
        report --list                           # List available scan results
        report --latest --format html          # Generate HTML report from latest scan
        report results.json --format pdf       # Generate PDF report from specific file
        report results.json --format html -o report.html  # Save HTML report to file
    """
    
    if not report_service:
        click.echo("Error: Services not initialized", err=True)
        ctx.exit(1)
    
    try:
        # Handle list command
        if list_results:
            exit_code = report_service.list_available_results()
            ctx.exit(exit_code)
        
        # Handle latest report generation
        if latest:
            report_options = {
                'output_format': output_format,
                'output_file': output,
                'template': template,
                'include_metadata': include_metadata
            }
            exit_code = report_service.generate_latest_report(report_options)
            # Provide clear exit messaging
            try:
                if exit_code == EXIT_SUCCESS:
                    click.echo("Report completed successfully (exit code 0).")
                elif exit_code == EXIT_CONFIG_ERROR:
                    click.echo("Report configuration error (exit code 3).")
                elif exit_code == EXIT_RUNTIME_ERROR:
                    click.echo("Report runtime error (exit code 2).")
                else:
                    click.echo(f"Report exited with code {exit_code}.")
            finally:
                ctx.exit(exit_code)
        
        # Handle specific file report generation
        if not results_file:
            click.echo("Error: Must specify a results file or use --latest/--list", err=True)
            click.echo("Use 'report --help' for usage information", err=True)
            ctx.exit(1)
        
        report_options = {
            'output_format': output_format,
            'output_file': output,
            'template': template,
            'include_metadata': include_metadata
        }
        
        exit_code = report_service.generate_report(results_file, report_options)
        # Provide clear exit messaging
        try:
            if exit_code == EXIT_SUCCESS:
                click.echo("Report completed successfully (exit code 0).")
            elif exit_code == EXIT_CONFIG_ERROR:
                click.echo("Report configuration error (exit code 3).")
            elif exit_code == EXIT_RUNTIME_ERROR:
                click.echo("Report runtime error (exit code 2).")
            else:
                click.echo(f"Report exited with code {exit_code}.")
        finally:
            ctx.exit(exit_code)
        
    except SystemExit:
        # Re-raise SystemExit to allow Click to handle it properly
        raise
    except Exception:
        if ctx.obj.get('config', {}).get('debug_mode'):
            import traceback
            click.echo(traceback.format_exc(), err=True)
        ctx.exit(1)

@cli.command()
@click.option('--license-tier', type=click.Choice(['standard', 'premium', 'enterprise']), 
              default='enterprise', help='License tier to show capabilities for')
@click.option('--detailed', is_flag=True, help='Show detailed capability information')
@click.option('--check-dependencies', is_flag=True, help='Verify all dependencies are available')
@click.pass_context
def status(ctx, license_tier, detailed, check_dependencies):
    """
    Show system status, capabilities, and dependency information.
    
    This command displays the current system status, available detection methods,
    and validates that all required dependencies are properly installed.
    """
    
    if not status_service:
        click.echo("Error: Services not initialized", err=True)
        ctx.exit(1)
    
    try:
        status_options = {
            'license_tier': license_tier,
            'detailed': detailed,
            'check_dependencies': check_dependencies
        }
        
        exit_code = status_service.show_status(status_options)
        ctx.exit(exit_code)
        
    except SystemExit:
        # Re-raise SystemExit to allow Click to handle it properly
        raise
    except Exception as e:
        click.echo(f"Status check failed: {e}", err=True)
        if ctx.obj.get('config', {}).get('debug_mode'):
            import traceback
            click.echo(traceback.format_exc(), err=True)
        ctx.exit(1)

@cli.command()
@click.argument('match_id')
@click.argument('verdict', type=click.Choice(['true_positive', 'false_positive', 'uncertain']))
@click.option('--notes', help='Optional notes about the feedback')
@click.option('--confidence', type=click.FloatRange(0.0, 1.0), help='Confidence in your verdict (0.0-1.0)')
@click.pass_context
def feedback(ctx, match_id, verdict, notes, confidence):
    """
    Submit feedback for a detection match to improve accuracy.
    
    This command allows you to provide feedback on detection results, which helps
    improve the ML models and reduce false positives in future scans.
    """
    
    if not scan_service:
        click.echo("Error: Services not initialized", err=True)
        ctx.exit(1)
    
    try:
        feedback_data = {
            'match_id': match_id,
            'verdict': verdict,
            'notes': notes,
            'confidence': confidence
        }
        
        exit_code = scan_service.submit_feedback(feedback_data)
        ctx.exit(exit_code)
        
    except SystemExit:
        # Re-raise SystemExit to allow Click to handle it properly
        raise
    except Exception as e:
        click.echo(f"Feedback submission failed: {e}", err=True)
        if ctx.obj.get('config', {}).get('debug_mode'):
            import traceback
            click.echo(traceback.format_exc(), err=True)
        ctx.exit(1)

@cli.command()
@click.option('--list', 'list_models', is_flag=True, help='List available ML models')
@click.option('--evaluate', type=click.Path(exists=True), help='Evaluate model performance on test data')
@click.option('--train', type=click.Path(exists=True), help='Train new model on labeled data')
@click.option('--export', type=click.Path(), help='Export current model to file')
@click.pass_context
def models(ctx, list_models, evaluate, train, export):
    """
    Manage and evaluate ML models used for detection.
    
    This command provides tools for managing the machine learning models that
    help reduce false positives and improve detection accuracy.
    """
    
    if not scan_service:
        click.echo("Error: Services not initialized", err=True)
        ctx.exit(1)
    
    try:
        model_options = {
            'list_models': list_models,
            'evaluate': evaluate,
            'train': train,
            'export': export
        }
        
        exit_code = scan_service.manage_models(model_options)
        ctx.exit(exit_code)
        
    except SystemExit:
        # Re-raise SystemExit to allow Click to handle it properly
        raise
    except Exception as e:
        click.echo(f"Model management failed: {e}", err=True)
        if ctx.obj.get('config', {}).get('debug_mode'):
            import traceback
            click.echo(traceback.format_exc(), err=True)
        ctx.exit(1)

@cli.command()
@click.option('--format', type=click.Choice(['table', 'json', 'markdown']), default='table', help='Output format')
@click.option('--output', '-o', type=click.Path(), help='Output file for results')
@click.option('--verbose', is_flag=True, help='Enable verbose output')
def help(ctx, format, output, verbose):
    """
    Show comprehensive help with all available commands and options.
    
    This command provides a complete overview of all Fortallix CLI commands,
    their usage, and available options for different verbosity levels.
    """
    try:
        help_data = {
            "cli_overview": {
                "description": "Fortallix - Enterprise PII/GDPR Detection CLI",
                "version": "0.9.0 Beta",
                "main_commands": ["scan", "status", "report", "feedback", "models", "help", "history", "ml_health", "generate_report", "switch_model"]
            },
            "all_commands": {
                "scan": {
                    "description": "Scan files/directories for PII violations and GDPR compliance issues",
                    "usage": "levox scan <path> [options]",
                    "key_options": [
                        "--license-tier", "--format", "--output", "--verbose", "--debug", "--telemetry",
                        "--max-file-size-mb", "--exclude-patterns", "--scan-optional", "--allow-fallback-parsing",
                        "--require-full-ast", "--cfg", "--cfg-confidence", "--report", "--no-report", "--dev", "--verbosity"
                    ]
                },
                "status": {
                    "description": "Show system status, capabilities, and dependency information",
                    "usage": "levox status [options]",
                    "key_options": ["--license-tier", "--detailed", "--check-dependencies"]
                },
                "report": {
                    "description": "Generate detailed reports from previous scan results",
                    "usage": "levox report [file] [options]",
                    "key_options": [
                        "--format", "--output", "--template", "--include-metadata", "--latest", "--list"
                    ]
                },
                "feedback": {
                    "description": "Submit feedback for detection matches to improve accuracy",
                    "usage": "levox feedback <match_id> <verdict> [options]",
                    "key_options": ["--notes", "--confidence"]
                },
                "feedback_stats": {
                    "description": "Show feedback statistics",
                    "usage": "levox feedback stats [options]",
                    "key_options": ["--days"]
                },
                "feedback_export": {
                    "description": "Export feedback data to JSONL format",
                    "usage": "levox feedback export <output_path> [options]",
                    "key_options": ["--limit"]
                },
                "models": {
                    "description": "Manage and evaluate ML models used for detection",
                    "usage": "levox models [options]",
                    "key_options": ["--list", "--evaluate", "--train", "--export", "--format", "--output", "--verbose"]
                },
                "history": {
                    "description": "Show scan history and available results for reporting",
                    "usage": "levox history [options]",
                    "key_options": ["--detailed", "--limit"]
                },
                "ml_health": {
                    "description": "Check ML system health and performance",
                    "usage": "levox ml_health [options]",
                    "key_options": ["--format", "--output", "--verbose"]
                },
                "switch_model": {
                    "description": "Switch to a different ML model",
                    "usage": "levox switch_model [options]",
                    "key_options": ["--model-id", "--auto", "--verbose"]
                },
                "generate_report": {
                    "description": "Generate reports from the last scan results",
                    "usage": "levox generate_report [options]",
                    "key_options": ["--format", "--output-dir", "--from-last-scan"]
                },
                "help": {
                    "description": "Show comprehensive help with all available commands and options",
                    "usage": "levox help [options]",
                    "key_options": ["--format", "--output", "--verbose"]
                }
            },
            "global_options": {
                "description": "Global options that apply to all commands",
                "options": [
                    "--version", "--verbose, -v", "--quiet, -q", "--config, -c", "--debug"
                ]
            },
            "toggle_flags": {
                "description": "Boolean toggle flags for controlling behavior",
                "scan_toggles": [
                    "--scan-optional/--no-scan-optional", "--allow-fallback-parsing", "--require-full-ast",
                    "--cfg, --deep-scan", "--telemetry", "--no-report", "--dev"
                ],
                "report_toggles": [
                    "--include-metadata", "--latest", "--list", "--from-last-scan"
                ],
                "output_toggles": [
                    "--detailed", "--check-dependencies", "--verbose"
                ],
                "ml_toggles": [
                    "--auto", "--list", "--evaluate", "--train", "--export"
                ]
            },
            "configuration_toggles": {
                "description": "Configuration-based toggles (set in config files)",
                "detection_toggles": [
                    "enable_ast", "enable_dataflow", "enable_ml", "enable_context_analysis",
                    "enable_compliance_audit", "enable_context_aware_filtering",
                    "enable_safe_literal_detection", "enable_variable_heuristics",
                    "enable_placeholder_detection", "enable_ml_monitoring"
                ],
                "performance_toggles": [
                    "enable_async", "cache_ast_parses", "enable_compression"
                ],
                "compliance_toggles": [
                    "include_security_checks", "include_dsar_checks", "include_deletion_checks",
                    "include_transfer_checks", "include_consent_checks", "include_retention_checks",
                    "enable_crypto_verification"
                ],
                "reporting_toggles": [
                    "enable_dashboards", "enable_trends", "enable_export"
                ]
            },
            "quick_examples": {
                "basic_scan": "levox scan /path/to/code",
                "verbose_scan": "levox scan /path/to/code --verbosity verbose",
                "debug_scan": "levox scan /path/to/code --verbosity debug",
                "generate_reports": "levox scan /path/to/code --report json --report html",
                "developer_mode": "levox scan /path/to/code --dev",
                "save_results": "levox scan /path/to/code --output results.json",
                "check_status": "levox status --detailed",
                "view_history": "levox history --detailed --limit 20",
                "cfg_analysis": "levox scan /path --cfg --cfg-confidence 0.7",
                "ml_health_check": "levox ml_health --verbose",
                "switch_best_model": "levox switch_model --auto",
                "feedback_stats": "levox feedback stats --days 30"
            }
        }
        
        if format == 'json':
            output_content = json.dumps(help_data, indent=2, default=str)
        elif format == 'markdown':
            output_content = _generate_markdown_help(help_data)
        else:
            # Default table format
            _display_help_table(help_data, verbose)
            return
        
        # Handle output
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                f.write(output_content)
            click.echo(f"Help documentation saved to {output}")
        else:
            click.echo(output_content)
            
    except Exception as e:
        click.echo(f"❌ Error generating help: {e}", err=True)
        if verbose:
            import traceback
            traceback.print_exc()


def _display_help_table(help_data, verbose):
    """Display help information in a formatted table."""
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    
    console = Console()
    
    # CLI Overview
    overview = help_data["cli_overview"]
    console.print(Panel(
        f"[bold blue]{overview['description']}[/bold blue]\n"
        f"[dim]Version: {overview['version']}[/dim]\n"
        f"[cyan]Available Commands: {len(overview['main_commands'])}[/cyan]",
        title="🚀 Fortallix CLI Overview",
        border_style="blue"
    ))
    
    # Global Options
    if "global_options" in help_data:
        console.print("\n[bold green]🌐 Global Options[/bold green]")
        global_panel = Panel(
            "\n".join([f"• {opt}" for opt in help_data["global_options"]["options"]]),
            title="🔧 Global Options (apply to all commands)",
            border_style="blue"
        )
        console.print(global_panel)
    
    # All Available Commands
    console.print("\n[bold green]📋 All Available Commands[/bold green]")
    commands_table = Table(show_header=True, header_style="bold magenta")
    commands_table.add_column("Command", style="cyan", width=15)
    commands_table.add_column("Description", style="white", width=50)
    commands_table.add_column("Usage", style="yellow", width=30)
    commands_table.add_column("Key Options", style="green", width=25)
    
    for cmd_name, cmd_info in help_data["all_commands"].items():
        # Show first 3 options, then indicate there are more
        options_display = ", ".join(cmd_info["key_options"][:3])
        if len(cmd_info["key_options"]) > 3:
            options_display += f" (+{len(cmd_info['key_options']) - 3} more)"
        
        commands_table.add_row(
            cmd_name,
            cmd_info["description"][:47] + "..." if len(cmd_info["description"]) > 50 else cmd_info["description"],
            cmd_info["usage"],
            options_display
        )
    
    console.print(commands_table)
    
    # Quick Examples
    console.print("\n[bold green]💡 Quick Examples[/bold green]")
    examples_table = Table(show_header=True, header_style="bold magenta")
    examples_table.add_column("Use Case", style="cyan")
    examples_table.add_column("Command", style="yellow")
    
    for use_case, command in help_data["quick_examples"].items():
        examples_table.add_row(use_case.replace("_", " ").title(), command)
    
    console.print(examples_table)
    
    # Footer
    console.print("\n[dim]💡 Tip: Use 'levox <command> --help' for detailed help on specific commands[/dim]")
    console.print("[dim]📚 For more information, visit the project documentation[/dim]")


def _generate_markdown_help(help_data):
    """Generate markdown format help documentation."""
    md_content = []
    
    # Header
    md_content.append(f"# {help_data['cli_overview']['description']}")
    md_content.append(f"**Version:** {help_data['cli_overview']['version']}")
    md_content.append("")
    
    # Global Options
    if "global_options" in help_data:
        md_content.append("## Global Options")
        md_content.append("")
        md_content.append("These options apply to all commands:")
        for option in help_data["global_options"]["options"]:
            md_content.append(f"- `{option}`")
        md_content.append("")
    
    # All Available Commands
    md_content.append("## All Available Commands")
    md_content.append("")
    
    for cmd_name, cmd_info in help_data["all_commands"].items():
        md_content.append(f"### {cmd_name}")
        md_content.append(f"**Description:** {cmd_info['description']}")
        md_content.append(f"**Usage:** `{cmd_info['usage']}`")
        md_content.append("**Key Options:**")
        for option in cmd_info["key_options"]:
            md_content.append(f"- `{option}`")
        md_content.append("")
    
    # Quick Examples
    md_content.append("## Quick Examples")
    md_content.append("")
    
    for use_case, command in help_data["quick_examples"].items():
        md_content.append(f"**{use_case.replace('_', ' ').title()}:**")
        md_content.append(f"```bash")
        md_content.append(command)
        md_content.append("")
    
    return "\n".join(md_content)


@cli.command()
@click.option('--detailed', is_flag=True, help='Show detailed scan information')
@click.option('--limit', type=int, default=10, help='Maximum number of scans to show')
@click.option('--clear', 'clear_all', is_flag=True, help='Clear all scan history and results')
@click.option('--clear-id', type=str, help='Clear specific scan result by ID (filename without extension)')
@click.option('--select', type=str, help='Select and show details for specific scan result by ID')
@click.option('--export', type=click.Path(), help='Export scan history to JSON file')
@click.pass_context
def history(ctx, detailed, limit, clear_all, clear_id, select, export):
    """
    Show scan history and available results for reporting.
    
    This command displays a list of recent scans and their results,
    making it easy to identify which scans to generate reports from.
    
    Additional features:
    • Clear all history: history --clear
    • Clear specific result: history --clear-id <scan_id>
    • Select specific result: history --select <scan_id>
    • Export history: history --export history.json
    """
    
    if not scan_service:
        click.echo("Error: Services not initialized", err=True)
        ctx.exit(1)
    
    try:
        # Handle clear all history
        if clear_all:
            if click.confirm("Are you sure you want to clear ALL scan history and results?"):
                cleared_count = scan_service.clear_all_scan_history()
                click.echo(f"✅ Cleared {cleared_count} scan results and history")
            else:
                click.echo("Operation cancelled")
            ctx.exit(0)
        
        # Handle clear specific result
        if clear_id:
            if scan_service.clear_specific_scan_result(clear_id):
                click.echo(f"✅ Cleared scan result: {clear_id}")
            else:
                click.echo(f"❌ Scan result not found: {clear_id}")
            ctx.exit(0)
        
        # Handle select specific result
        if select:
            result_details = scan_service.get_specific_scan_result(select)
            if result_details:
                click.echo(f"📋 Details for scan: {select}")
                click.echo("=" * 80)
                click.echo(f"📁 File: {result_details['file_path']}")
                click.echo(f"📁 Scan Path: {result_details['scan_path']}")
                click.echo(f"🚨 Issues: {result_details['total_issues']}")
                click.echo(f"🔓 License: {result_details['license_tier']}")
                click.echo(f"📅 Timestamp: {result_details['timestamp']}")
                click.echo()
                click.echo("💡 To generate a report from this scan:")
                click.echo(f"   report {result_details['file_path']} --format html")
            else:
                click.echo(f"❌ Scan result not found: {select}")
            ctx.exit(0)
        
        # Handle export history
        if export:
            exported_count = scan_service.export_scan_history(export)
            click.echo(f"✅ Exported {exported_count} scan results to: {export}")
            ctx.exit(0)
        
        # Get scan history
        scan_history = scan_service.get_scan_history()
        available_results = scan_service.list_available_scan_results()
        
        if not scan_history and not available_results:
            click.echo("No scan history found. Run a scan first to generate results.")
            ctx.exit(0)
        
        # Display scan history
        if scan_history:
            click.echo(f"📊 Recent Scans (Last {min(limit, len(scan_history))}):")
            click.echo("=" * 80)
            
            for i, scan in enumerate(scan_history[-limit:], 1):
                scan_time = scan.get('scan_time', 0)
                total_issues = scan.get('total_issues', 0)
                timestamp = scan.get('timestamp', 'Unknown')[:19] if scan.get('timestamp') != 'Unknown' else 'Unknown'
                
                click.echo(f"{i:2d}. {Path(scan['scan_path']).name}")
                click.echo(f"    📁 Path: {scan['scan_path']}")
                click.echo(f"    ⏱️  Time: {scan_time:.2f}s")
                click.echo(f"    🚨 Issues: {total_issues}")
                click.echo(f"    🔓 License: {scan.get('license_tier', 'Unknown')}")
                click.echo(f"    📅 {timestamp}")
                if scan.get('results_file'):
                    click.echo(f"    💾 Results: {Path(scan['results_file']).name}")
                click.echo()
        else:
            click.echo("📊 Recent Scans: No recent scans in memory")
            click.echo("(This is normal for existing installations - scan history will be populated with new scans)")
            click.echo()
        
        # Display available results
        if available_results:
            click.echo(f"📋 Available Results for Reporting (Last {min(limit, len(available_results))}):")
            click.echo("=" * 80)
            
            for i, result in enumerate(available_results[:limit], 1):
                timestamp = result.get('timestamp', 'Unknown')[:19] if result.get('timestamp') != 'Unknown' else 'Unknown'
                scan_id = Path(result['file_path']).stem  # Get filename without extension
                
                click.echo(f"{i:2d}. {Path(result['file_path']).name}")
                click.echo(f"    🆔 ID: {scan_id}")
                click.echo(f"    📁 Scan: {Path(result['scan_path']).name}")
                click.echo(f"    🚨 Issues: {result['total_issues']}")
                click.echo(f"    🔓 License: {result['license_tier']}")
                click.echo(f"    📅 {timestamp}")
                click.echo()
        else:
            click.echo("📋 Available Results: No scan results found")
            click.echo("Run a scan first to generate results for reporting")
            click.echo()
        
        # Show usage examples
        click.echo("💡 Usage Examples:")
        click.echo("  • report --list                    # List all available results")
        click.echo("  • report --latest --format html    # Generate HTML report from latest scan")
        click.echo("  • history --select <scan_id>       # Show details for specific scan")
        click.echo("  • history --clear-id <scan_id>     # Clear specific scan result")
        click.echo("  • history --clear                  # Clear all scan history")
        click.echo("  • history --export history.json    # Export scan history")
        if available_results:
            latest_file = available_results[0]['file_path']
            click.echo(f"  • report {latest_file} --format pdf  # Generate PDF from specific file")
        
    except Exception as e:
        click.echo(f"Failed to show scan history: {e}", err=True)
        if ctx.obj.get('config', {}).get('debug_mode'):
            import traceback
            click.echo(traceback.format_exc(), err=True)
        ctx.exit(1)
    
    # Exit successfully
    ctx.exit(0)


@cli.command()
@click.option('--format', '-f', type=click.Choice(['json', 'html', 'pdf', 'table', 'markdown']), 
              default='html', help='Report format (default: html)')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
@click.option('--latest', is_flag=True, help='Generate report from latest scan')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
def generate_report(format, output, latest, verbose):
    """
    Generate a report from the most recent scan results.
    
    This command creates a formatted report from the latest scan results.
    """
    try:
        # Initialize services
        config = load_default_config()
        initialize_services(config)
        
        if not report_service:
            click.echo("❌ Report service not available")
            return EXIT_RUNTIME_ERROR
        
        # Get the latest scan results
        results_dir = Path.home() / ".levox" / "scan_results"
        if not results_dir.exists():
            click.echo("❌ No scan results found. Run a scan first.")
            return EXIT_RUNTIME_ERROR
        
        # Find the latest scan result file
        result_files = list(results_dir.glob("levox_scan_*.json"))
        if not result_files:
            click.echo("❌ No scan results found. Run a scan first.")
            return EXIT_RUNTIME_ERROR
        
        # Sort by modification time and get the latest
        latest_file = max(result_files, key=lambda f: f.stat().st_mtime)
        
        if verbose:
            click.echo(f"📁 Using scan results: {latest_file.name}")
        
        # Generate the report
        report_options = {
            'format': format,
            'output': output,
            'verbose': verbose
        }
        
        exit_code = report_service.generate_report(str(latest_file), report_options)
        
        if exit_code == EXIT_SUCCESS:
            click.echo(f"✅ Report generated successfully in {format.upper()} format")
            if output:
                click.echo(f"📄 Saved to: {output}")
        else:
            click.echo("⚠️ Report generation completed with warnings")
        
        return exit_code
        
    except Exception as e:
        click.echo(f"❌ Error generating report: {e}")
        return EXIT_RUNTIME_ERROR


@cli.command()
def set_report_directory():
    """Choose where reports are saved using Windows Explorer."""
    try:
        import tkinter as tk
        from tkinter import filedialog
        import os
        
        # Hide the main tkinter window
        root = tk.Tk()
        root.withdraw()
        
        # Open folder picker dialog
        folder_path = filedialog.askdirectory(
            title="Choose Directory for Fortallix Reports",
            initialdir=os.path.expanduser("~")
        )
        
        if folder_path:
            # Save the selected directory to configuration
            config_path = os.path.expanduser("~/.levox/config.yaml")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            
            # Load existing config or create new
            config = {}
            if os.path.exists(config_path):
                try:
                    import yaml
                    with open(config_path, 'r') as f:
                        config = yaml.safe_load(f) or {}
                except:
                    pass
            
            # Update report directory
            config['report_directory'] = folder_path
            
            # Save updated config
            try:
                import yaml
                with open(config_path, 'w') as f:
                    yaml.dump(config, f, default_flow_style=False)
                
                click.echo(f"✅ Report directory set to: {folder_path}")
                click.echo(f"📁 Reports will now be saved to: {folder_path}")
                click.echo(f"💾 Configuration saved to: {config_path}")
                
            except Exception as e:
                click.echo(f"❌ Failed to save configuration: {e}")
                click.echo(f"📁 Selected directory: {folder_path}")
                click.echo("💡 You can manually set this in your config file")
        else:
            click.echo("❌ No directory selected. Report directory unchanged.")
            
    except ImportError:
        click.echo("❌ tkinter not available. Please install tkinter or manually set report directory in config.")
    except Exception as e:
        click.echo(f"❌ Error setting report directory: {e}")


if __name__ == '__main__':
    cli()
