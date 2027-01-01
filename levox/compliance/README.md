# Levox GDPR Compliance Module

A production-grade GDPR compliance auditing system that seamlessly integrates with the existing Levox architecture. This module provides comprehensive GDPR compliance analysis, including Article 32 security checks, DSAR automation, right to be forgotten analysis, and cross-border data transfer detection.

## Features

### 🔒 GDPR Compliance Analysis
- **Article 32 Security Checks**: Scan for weak crypto, plaintext secrets, missing encryption flows
- **DSAR Automation**: Detect presence/absence of functions enabling user data export
- **Right to be Forgotten**: Trace whether personal data persistence lacks deletion/erasure endpoints
- **Cross-border Data Transfer**: Identify use of third-party APIs/services with servers outside EU/EEA

### 📊 Comprehensive Reporting
- **Executive Summary**: High-level compliance overview with actionable insights
- **Per-Article Findings**: Detailed breakdown by GDPR article
- **Severity Distribution**: Visual representation of issue severity levels
- **Remediation Checklist**: Actionable steps to achieve compliance
- **Multiple Formats**: Rich console, JSON, Markdown, and HTML output

### 🔐 Audit Trail System
- **Cryptographic Integrity**: SHA-256 hash chain verification (Enterprise tier)
- **Log Rotation**: Automatic log management with compression
- **Performance Monitoring**: Integration with existing Levox monitoring
- **Export Capabilities**: Multiple format support for compliance reporting

### 🎯 License Tier Integration
- **Standard**: Basic compliance checks and reporting
- **Premium**: Advanced analysis, dashboards, and audit logging
- **Enterprise**: Full feature set including cryptographic verification and trend analysis

## Architecture

```
levox/compliance/
├── __init__.py              # Main GDPRComplianceEngine class
├── models.py                # Data structures and enums
├── gdpr_analyzer.py         # GDPR analysis logic
├── audit_logger.py          # Audit trail system
├── reporting.py             # Report generation
└── README.md               # This file
```

### Core Components

1. **GDPRComplianceEngine**: Main orchestrator that integrates with DetectionEngine
2. **GDPRAnalyzer**: Rule-driven and AST-driven GDPR compliance analysis
3. **ComplianceAuditLogger**: Comprehensive audit trail with cryptographic verification
4. **ComplianceReporter**: Rich reporting with multiple output formats

## Installation

The compliance module is included with Levox and requires no additional installation. However, ensure you have the appropriate license tier:

- **Standard**: Basic compliance features
- **Premium**: Full compliance analysis and reporting
- **Enterprise**: Advanced features including cryptographic verification

## Usage

### Command Line Interface

```bash
# Basic compliance audit
levox compliance /path/to/project

# Advanced compliance audit with custom options
levox compliance /path/to/project \
  --level strict \
  --output compliance_report.md \
  --format markdown \
  --no-security \
  --no-dsar

# Export to different formats
levox compliance /path/to/project --output report.json --format json
levox compliance /path/to/project --output report.html --format html
```

### Python API

```python
from levox.compliance import GDPRComplianceEngine, ComplianceAuditOptions

# Initialize compliance engine
engine = GDPRComplianceEngine()

# Configure audit options
options = ComplianceAuditOptions(
    gdpr_check_level="strict",
    include_security_checks=True,
    include_dsar_checks=True,
    include_deletion_checks=True,
    include_transfer_checks=True
)

# Run compliance audit
result = engine.run_compliance_audit("/path/to/project", options)

# Access results
print(f"Compliance Score: {result.compliance_score}/100")
print(f"Total Issues: {result.total_issues}")
print(f"Is Compliant: {result.is_compliant}")

# Generate report
report = engine.reporter.generate_compliance_report(result)
print(report)
```

## Configuration

### Core Configuration

Add compliance settings to your Levox configuration:

```yaml
# config.yaml
enable_compliance_audit: true
gdpr_check_level: "standard"  # basic, standard, strict
audit_log_retention_days: 90
```

### License Features

Compliance features are automatically enabled based on your license tier:

```python
# Check feature availability
if config.license.features.get('compliance_audit'):
    # Run compliance audit
    pass

# Available features by tier
standard_features = ['basic_compliance']
premium_features = ['compliance_audit', 'gdpr_analysis', 'compliance_reporting', 'audit_logging']
enterprise_features = ['crypto_verification', 'trend_analysis']
```

## GDPR Articles Supported

The module covers key GDPR articles including:

- **Article 5**: Principles of processing
- **Article 6**: Lawfulness of processing
- **Article 7**: Conditions for consent
- **Article 15**: Right of access (DSAR)
- **Article 17**: Right to erasure (Right to be forgotten)
- **Article 25**: Data protection by design
- **Article 30**: Records of processing activities
- **Article 32**: Security of processing
- **Article 44-49**: Cross-border data transfers

## Compliance Scoring

The module provides a 0-100 compliance score based on:

- **Issue Severity**: Critical (10), High (7), Medium (4), Low (1)
- **Coverage Bonus**: Additional points for comprehensive checking
- **Penalty System**: Score reduction based on found issues

### Score Interpretation

- **90-100**: EXCELLENT - Industry leading compliance practices
- **80-89**: GOOD - Strong compliance foundation with minor gaps
- **70-79**: FAIR - Basic compliance in place, significant improvements needed
- **60-69**: POOR - Major compliance gaps, immediate action required
- **0-59**: CRITICAL - Severe compliance failures, urgent intervention needed

## Audit Logging

### Log Files

- `compliance_audit.log`: Human-readable audit trail
- `compliance_audit.json`: Structured JSON data with hash chain
- `compliance_summary.json`: Aggregated compliance metrics

### Log Rotation

- Automatic rotation at 100MB
- Compression of rotated logs
- Configurable retention period (default: 90 days)

### Cryptographic Verification

Enterprise tier includes SHA-256 hash chain verification:

```python
# Verify log integrity
integrity_result = logger.verify_log_integrity()
if integrity_result['status'] == 'success':
    print("Log integrity verified")
else:
    print(f"Log integrity issues: {integrity_result['broken_links']}")
```

## Reporting

### Report Formats

1. **Rich Console**: Interactive display with colors and formatting
2. **Markdown**: Structured documentation for documentation systems
3. **JSON**: Machine-readable format for integration
4. **HTML**: Web-friendly format with styling

### Report Sections

- Executive Summary
- Detailed Findings
- Severity Distribution
- GDPR Article Breakdown
- Remediation Checklist
- Compliance Dashboard (Premium/Enterprise)
- Trend Analysis (Enterprise)

## Integration

### With DetectionEngine

The compliance module seamlessly integrates with the existing Levox detection pipeline:

```python
# Standard PII detection + GDPR compliance
detection_result = detection_engine.scan_project(project_path)
compliance_result = compliance_engine.run_compliance_audit(project_path, options)

# Combined analysis
all_issues = detection_result.matches + compliance_result.compliance_issues
```

### With Performance Monitoring

Compliance operations are automatically tracked:

```python
# Performance metrics are automatically recorded
performance_stats = performance_monitor.get_stats("compliance_audit_logging")
print(f"Average audit duration: {performance_stats['average_duration']:.2f}s")
```

## Error Handling

The module includes comprehensive error handling:

```python
try:
    result = engine.run_compliance_audit(project_path, options)
except DetectionError as e:
    print(f"Detection failed: {e}")
except LicenseError as e:
    print(f"License issue: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Testing

Run the compliance module tests:

```bash
python test_compliance.py
```

This will verify:
- Module imports
- Model instantiation
- Analyzer functionality
- Logger operations
- Reporter capabilities

## Performance Considerations

- **Incremental Analysis**: Reuse existing detection results
- **Parallel Processing**: Leverage existing Levox threading
- **Memory Management**: Efficient handling of large codebases
- **Caching**: Pattern compilation and AST parsing optimization

## Security Features

- **Cryptographic Verification**: SHA-256 hash chains for audit integrity
- **Secure Logging**: Atomic file operations and rotation
- **Access Control**: License-based feature gating
- **Data Sanitization**: Safe handling of sensitive information

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure compliance module is properly installed
2. **License Errors**: Check license tier for required features
3. **File Permission Errors**: Verify write access to log directories
4. **Memory Issues**: Adjust file size limits in configuration

### Debug Mode

Enable debug logging for troubleshooting:

```python
import logging
logging.getLogger('levox.compliance').setLevel(logging.DEBUG)
```

## Contributing

The compliance module follows Levox coding standards:

- Comprehensive docstrings and type hints
- Exception handling and logging
- Unit test coverage
- Performance monitoring integration
- Rich console formatting

## License

This module is part of Levox and subject to the same licensing terms. Compliance features require appropriate license tier activation.

## Support

For support and questions:
- Check the main Levox documentation
- Review error logs and compliance reports
- Verify license tier and feature availability
- Test with the provided test script
