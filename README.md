# Corruption Detection and Recovery Service (CDRS)

A comprehensive, standalone service for detecting and recovering from system corruption caused by unexpected session termination, power outages, or other system failures.

## Overview

The CDRS provides robust protection against corruption in software development projects by offering:

- **Automated corruption detection** across file system, context, and pending changes
- **Multi-mode recovery** including automatic, manual, and rollback options
- **Reusable service architecture** that integrates with multiple processes
- **Comprehensive validation** and integrity checking
- **Audit trails** and monitoring capabilities

## Quick Start

### Installation

#### Option 1: Standalone Installation (Recommended)
```bash
# Clone the repository
git clone https://github.com/your-org/cdrs_standalone.git
cd cdrs_standalone

# Install dependencies
pip install -r requirements.txt

# Run the service
python cdrs_standalone.py --help
```

#### Option 2: Integration with Pending Changes Framework
```bash
# Copy CDRS to your project's .cdrs directory
cp -r cdrs_standalone/.cdrs/ your_project/.cdrs/

# The service will automatically integrate with your existing framework
```

### Basic Usage

```bash
# Check for corruption in current directory
python cdrs_standalone.py detect --target=. --type=all

# Validate system integrity
python cdrs_standalone.py validate --target=. --level=comprehensive

# Repair detected issues automatically
python cdrs_standalone.py repair --target=. --mode=auto

# Create a checkpoint before operations
python cdrs_standalone.py checkpoint --target=. --description="Before major changes"
```

## Service Components

### 1. Corruption Detection Engine
- **File System Detection**: Atomic write validation, syntax checking, cross-reference validation
- **Context Corruption Detection**: Completeness, consistency, currency, and dependency validation
- **Pending Changes Detection**: Integrity, dependency, conflict, and completeness checking

### 2. Recovery Action Manager
- **Automatic Recovery**: File repair, context restoration, change cleanup, state reconciliation
- **Manual Recovery**: Interactive repair, selective restoration, conflict resolution
- **Rollback Recovery**: Checkpoint rollback, incremental rollback, selective rollback

### 3. Configuration Management
- **Hierarchical Configuration Discovery**: Automatically discovers and merges configurations from multiple sources
- **Priority-based Overrides**: Higher priority configurations override lower priority ones
- **Self-Discovery Principles**: Configurations are discovered dynamically throughout the project

## Command Reference

### Detection Commands

```bash
# Check for corruption
python cdrs_standalone.py detect --target=<path> --type=<file|context|pending_changes|all>

# Validate system integrity
python cdrs_standalone.py validate --target=<path> --level=<basic|comprehensive>

# Scan for specific corruption types
python cdrs_standalone.py scan --target=<path> --corruption-type=<atomic_write|syntax|dependency>
```

### Recovery Commands

```bash
# Automatic recovery
python cdrs_standalone.py repair --target=<path> --mode=auto

# Manual recovery with user guidance
python cdrs_standalone.py repair --target=<path> --mode=manual

# Rollback to previous state
python cdr_standalone.py repair --target=<path> --mode=rollback --checkpoint=<checkpoint_id>

# Selective component recovery
python cdrs_standalone.py repair --target=<path> --mode=selective --components=<files|context|changes>
```

### Backup and Checkpoint Commands

```bash
# Create checkpoint
python cdrs_standalone.py checkpoint --target=<path> --description=<description>

# List available checkpoints
python cdrs_standalone.py list-checkpoints --target=<path>

# Restore from checkpoint
python cdrs_standalone.py restore --target=<path> --checkpoint=<checkpoint_id>

# Clean old checkpoints
python cdrs_standalone.py cleanup --target=<path> --keep=<number>
```

## Configuration

### Service Configuration File

Create a `.cdrs/config.yaml` file in your project root:

```yaml
# .cdrs/config.yaml
version: "1.0"
project_type: "generic"
description: "CDRS configuration for your project"

detection:
  file_system:
    atomic_write_check: true
    syntax_validation: true
    cross_reference_check: true
    integrity_check: true
    permission_check: true
  context:
    completeness_check: true
    consistency_check: true
    currency_check: true
    dependency_check: true
    size_limit_check: true
    max_context_size_mb: 10

recovery:
  automatic_modes:
    - file_repair
    - context_restoration
    - change_cleanup
    - state_reconciliation
  manual_modes:
    - interactive_repair
    - selective_restoration
    - conflict_resolution
  rollback_modes:
    - checkpoint_rollback
    - incremental_rollback
    - selective_rollback

integration:
  hooks:
    pre_operation: true
    post_operation: true
    error_recovery: true

performance:
  cache_detection_results: true
  cache_duration_minutes: 10
  skip_unchanged_files: true
  parallel_file_processing: true
  max_concurrent_operations: 4

monitoring:
  health_check_interval_minutes: 30
  alert_threshold_issues: 5
  log_level: "info"
  metrics_collection: true
  audit_trail: true
  diagnostic_reports: true

backup:
  auto_create_checkpoints: true
  checkpoint_interval_minutes: 30
  max_checkpoints: 24
  checkpoint_retention_days: 7
  backup_on_critical_operations: true

troubleshooting:
  auto_detect_common_issues: true
  auto_fix_common_issues: true
  runtime_issue_detection: true
  self_healing_enabled: true
```

### Configuration Discovery

CDRS automatically discovers configurations using a hierarchical approach:

1. **Base Defaults**: `.cdrs/templates/base-template.yaml`
2. **Meta-Project Configs**: `meta_project/.cdrs/config.yaml`
3. **Framework Configs**: `frameworks/*/cdrs/config.yaml`
4. **Discovered Configs**: Any `.cdrs/config.yaml` files found in the project
5. **Project Config**: `.cdrs/config.yaml` (highest priority)

## Integration Scenarios

### Scenario 1: Standalone CDRS (No Pending Changes Framework)

Use this when CDRS operates independently:

```bash
# Navigate to your project
cd your_project

# Run CDRS directly
python /path/to/cdrs_standalone/cdrs_standalone.py detect --target=.

# Or add to your project's scripts
echo "python /path/to/cdrs_standalone/cdrs_standalone.py detect --target=." > check_integrity.sh
chmod +x check_integrity.sh
```

**Benefits:**
- No dependencies on other frameworks
- Simple integration
- Full control over CDRS operations

### Scenario 2: CDRS with Pending Changes Framework

Use this when CDRS integrates with a pending changes system:

```bash
# Copy CDRS to your project
cp -r cdrs_standalone/.cdrs/ your_project/.cdrs/

# CDRS will automatically integrate with your framework
# It will detect and handle pending changes corruption
```

**Benefits:**
- Automatic integration with existing workflows
- Handles pending changes corruption
- Seamless operation with framework operations

## Integration Points

### Bootstrap Process Integration

The CDRS integrates seamlessly with bootstrap processes:

1. **Pre-bootstrap validation**: Check system integrity before starting
2. **Corruption detection**: Identify any corruption issues
3. **Automatic recovery**: Apply fixes if corruption is detected
4. **Post-recovery validation**: Verify recovery success
5. **Continue bootstrap**: Proceed with normal bootstrap process

### Critical Process Integration

For protecting critical operations:

1. **Pre-operation checkpoints**: Create checkpoints before critical operations
2. **Post-operation validation**: Verify operation success
3. **Error recovery**: Apply recovery if operations fail
4. **State reconciliation**: Ensure system consistency

## Recovery Modes

### Automatic Recovery

**When to Use**: Minor corruption, trusted recovery procedures
**Process**: 
1. Detect corruption type
2. Apply appropriate recovery script
3. Validate recovery success
4. Log all actions

**Examples**:
- Fixing malformed JSON files
- Restoring missing context files
- Cleaning up partial change files

### Manual Recovery

**When to Use**: Complex corruption, user oversight required
**Process**:
1. Present corruption details to user
2. Guide user through recovery steps
3. Apply user-approved recovery actions
4. Validate and log recovery

**Examples**:
- Resolving conflicting changes
- Selective component restoration
- Complex state reconciliation

### Rollback Recovery

**When to Use**: Major corruption, return to known good state
**Process**:
1. Identify available checkpoints
2. Select appropriate rollback point
3. Apply rollback procedure
4. Validate rollback success

**Examples**:
- Full system rollback to last checkpoint
- Incremental rollback through recent changes
- Selective component rollback

## Monitoring and Auditing

### Audit Logs

All CDRS operations are logged for monitoring and troubleshooting:

```bash
# View recent operations
tail -f .cdrs/logs/cdrs_audit.log

# Search for specific operations
grep "repair" .cdrs/logs/cdrs_audit.log

# Generate operation reports
python cdrs_standalone.py report --type=operations --date-range="last_7_days"
```

### Monitoring Integration

The CDRS can integrate with monitoring systems:

```bash
# Health check endpoint
python cdrs_standalone.py health-check

# Metrics export
python cdrs_standalone.py metrics --format=json

# Status reporting
python cdrs_standalone.py status --detailed
```

## Error Handling

### Common Error Scenarios

1. **File System Corruption**
   - **Detection**: Atomic write failures, syntax errors
   - **Recovery**: File repair, content restoration
   - **Prevention**: Atomic operations, validation

2. **Context Corruption**
   - **Detection**: Missing files, inconsistent data
   - **Recovery**: Context restoration, dependency resolution
   - **Prevention**: Checkpointing, validation

3. **Pending Changes Corruption**
   - **Detection**: Invalid JSON, missing dependencies
   - **Recovery**: Change cleanup, dependency resolution
   - **Prevention**: Atomic writes, validation

### Error Recovery Procedures

Each error type has specific recovery procedures:

1. **Assessment**: Identify error type and scope
2. **Isolation**: Isolate affected components
3. **Recovery**: Apply appropriate recovery procedure
4. **Validation**: Verify recovery success
5. **Documentation**: Log all actions and results

## Best Practices

### Integration Best Practices

1. **Early Integration**: Integrate CDRS early in development
2. **Comprehensive Coverage**: Protect all critical operations
3. **Regular Testing**: Test recovery procedures regularly
4. **Monitoring**: Monitor CDRS operations and performance

### Recovery Best Practices

1. **Checkpoint Regularly**: Create checkpoints before major operations
2. **Validate Frequently**: Regular validation prevents corruption accumulation
3. **Test Recovery**: Regularly test recovery procedures
4. **Document Procedures**: Maintain clear recovery documentation

### Performance Considerations

1. **Efficient Detection**: Optimize detection algorithms for performance
2. **Selective Recovery**: Only recover what's necessary
3. **Resource Management**: Manage memory and disk usage efficiently
4. **Parallel Processing**: Use parallel processing where appropriate

## Troubleshooting

### Common Issues

1. **Detection Failures**
   - **Cause**: Configuration issues, permission problems
   - **Solution**: Check configuration, verify permissions

2. **Recovery Failures**
   - **Cause**: Insufficient recovery data, complex corruption
   - **Solution**: Use manual recovery, escalate to rollback

3. **Performance Issues**
   - **Cause**: Large datasets, inefficient algorithms
   - **Solution**: Optimize algorithms, use selective processing

### Debug Mode

Enable debug mode for troubleshooting:

```bash
# Enable debug logging
python cdrs_standalone.py debug --enable

# Run with verbose output
python cdrs_standalone.py detect --target=. --verbose

# Generate debug report
python cdrs_standalone.py debug --report
```

## Development

### Contributing

Contributions are welcome! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Building from Source

```bash
# Clone the repository
git clone https://github.com/your-org/cdrs_standalone.git
cd cdrs_standalone

# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Build documentation
sphinx-build docs/ docs/_build/
```

### Testing

```bash
# Run all tests
python -m pytest

# Run specific test module
python -m pytest tests/test_detection.py

# Run with coverage
python -m pytest --cov=cdrs_standalone
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

### Getting Help

- **Documentation**: See the docs directory
- **Issues**: Report issues via GitHub Issues
- **Discussions**: Join discussions in GitHub Discussions

### Contact

For questions or support, please contact:
- Email: support@your-org.com
- Website: https://your-org.com/cdrs

## Cross-Reference Links

- [Configuration Templates](templates/)
- [Integration Examples](integration/)
- [API Documentation](docs/)
- [Issue Tracking](https://github.com/your-org/cdrs_standalone/issues)

## Changelog

### Version 1.0.0
- Initial standalone release
- Complete rewrite for standalone operation
- Hierarchical configuration discovery
- Enhanced error handling and logging
- Comprehensive documentation