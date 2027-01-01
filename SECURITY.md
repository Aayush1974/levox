# Security Configuration and Best Practices

## Overview
This document outlines the security measures implemented in Levox to protect against common vulnerabilities and ensure secure operation.

## Security Features Implemented

### 1. Input Validation and Sanitization
- **Regex Pattern Validation**: All regex patterns are validated to prevent ReDoS (Regular Expression Denial of Service) attacks
- **Path Traversal Protection**: File paths are validated to prevent directory traversal attacks
- **YAML Loading Security**: Safe YAML loading with size limits to prevent YAML bomb attacks
- **Pickle Deserialization Security**: Restricted unpickler that only allows safe classes

### 2. File Handling Security
- **Secure Temporary Files**: Uses `tempfile.mkstemp()` with proper permissions (0o600)
- **Atomic File Operations**: Temporary files are used for atomic writes
- **Path Validation**: All file paths are validated before operations
- **Permission Checks**: File and directory permissions are verified

### 3. Error Handling and Information Disclosure Prevention
- **Sanitized Error Messages**: Error details are hidden in production mode
- **Debug Mode Control**: Sensitive information only shown when `LEVOX_DEBUG=1`
- **Exception Sanitization**: PII data is redacted from error messages and logs

### 4. Logging Security
- **PII Redaction**: Potential PII patterns are automatically redacted from logs
- **Structured Logging**: Uses structured logging to avoid accidental PII exposure
- **Log Level Control**: Debug information is controlled by environment variables

### 5. Configuration Security
- **Safe Configuration Loading**: Configuration files are loaded with size limits
- **Input Validation**: All configuration values are validated
- **Default Security Settings**: Secure defaults are applied when configuration is missing

## Security Configuration

### Environment Variables
- `LEVOX_DEBUG=1`: Enable debug mode (shows detailed error messages)
- `LEVOX_SECURE_MODE=1`: Enable additional security restrictions

### File Size Limits
- Maximum configuration file size: 1MB
- Maximum regex pattern length: 10,000 characters
- Maximum file size for processing: Configurable (default 100MB)

### Allowed Libraries
The following libraries are whitelisted for dynamic imports:
- numpy, pandas, sklearn, scipy, matplotlib, seaborn
- requests, urllib3, json, yaml, csv, xml, re
- datetime, time, os, sys, pathlib, collections
- itertools, functools, operator, math, statistics

## Security Best Practices

### For Developers
1. **Never log raw user input** - Always sanitize before logging
2. **Validate all inputs** - Check file paths, regex patterns, and configuration values
3. **Use safe deserialization** - Never use `pickle.load()` without restrictions
4. **Handle errors securely** - Don't expose sensitive information in error messages
5. **Use secure file operations** - Always validate paths and use atomic operations

### For Administrators
1. **Run with minimal privileges** - Don't run as root unless necessary
2. **Monitor logs** - Check for security-related warnings and errors
3. **Keep dependencies updated** - Regularly update all dependencies
4. **Use secure configuration** - Store sensitive configuration in environment variables
5. **Enable audit logging** - Use the built-in audit logging features

## Security Monitoring

### Log Patterns to Monitor
- `SECURITY:` prefixed messages indicate security-related events
- `[REDACTED]` in logs indicates PII was sanitized
- Pattern compilation failures may indicate malicious regex patterns
- File access errors may indicate path traversal attempts

### Recommended Monitoring
1. Monitor for failed pattern compilations
2. Watch for file access errors
3. Check for configuration loading failures
4. Monitor memory usage for potential DoS attacks
5. Track error rates and patterns

## Vulnerability Reporting

If you discover a security vulnerability in Levox, please report it responsibly:
1. Do not disclose the vulnerability publicly
2. Contact the security team at security@levox.ai
3. Provide detailed information about the vulnerability
4. Allow reasonable time for the issue to be fixed before disclosure

## Security Updates

Security updates are released as needed. Subscribe to security announcements to stay informed about:
- New security features
- Vulnerability fixes
- Security best practice updates
- Configuration changes

## Compliance

Levox is designed to help with compliance requirements including:
- GDPR (General Data Protection Regulation)
- CCPA (California Consumer Privacy Act)
- SOX (Sarbanes-Oxley Act)
- HIPAA (Health Insurance Portability and Accountability Act)

The security measures implemented help ensure that Levox itself complies with security best practices and can be safely used in regulated environments.
