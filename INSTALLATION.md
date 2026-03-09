# CDRS Installation Guide

This guide provides detailed instructions for installing and setting up the Corruption Detection and Recovery Service (CDRS) in both standalone and integrated scenarios.

## Prerequisites

- Python 3.7 or higher
- Git (for cloning the repository)
- Basic command line knowledge

## Installation Scenarios

### Scenario 1: Standalone Installation (Recommended)

Use this installation method when you want CDRS to operate independently without integration with other frameworks.

#### Step 1: Clone the Repository

```bash
# Clone the CDRS repository
git clone https://github.com/your-org/cdrs_standalone.git
cd cdrs_standalone
```

#### Step 2: Install Dependencies

```bash
# Install required Python packages
pip install -r requirements.txt
```

#### Step 3: Verify Installation

```bash
# Test the installation
python cdrs_standalone.py --help

# Expected output should show the help menu with available commands
```

#### Step 4: Basic Configuration

Create a basic configuration file:

```bash
# Create the .cdrs directory structure
mkdir -p .cdrs/templates

# Copy the base template
cp templates/base-template.yaml .cdrs/templates/

# Create a project-specific config
cat > .cdrs/config.yaml << EOF
version: "1.0"
project_type: "generic"
description: "CDRS configuration for standalone project"

detection:
  file_system:
    atomic_write_check: true
    syntax_validation: true
    cross_reference_check: true

recovery:
  automatic_modes:
    - file_repair
    - context_restoration

performance:
  cache_detection_results: true
  cache_duration_minutes: 10

monitoring:
  log_level: "info"
  audit_trail: true
EOF
```

#### Step 5: Test Basic Functionality

```bash
# Test corruption detection
python cdrs_standalone.py detect --target=. --type=file_system

# Test checkpoint creation
python cdrs_standalone.py checkpoint --target=. --description="Initial setup"

# Test repair functionality
python cdrs_standalone.py repair --target=. --mode=auto
```

### Scenario 2: Integration with Pending Changes Framework

Use this installation method when you want CDRS to integrate with an existing pending changes framework.

#### Step 1: Prepare Your Project

Ensure your project has a `.cdrs` directory structure:

```bash
# Navigate to your project
cd your_existing_project

# Create .cdrs directory if it doesn't exist
mkdir -p .cdrs
mkdir -p .cdrs/templates
mkdir -p .cdrs/integration
```

#### Step 2: Copy CDRS Files

```bash
# Copy CDRS files to your project
cp -r /path/to/cdrs_standalone/.cdrs/* .cdrs/

# Copy the standalone script to your project root
cp /path/to/cdrs_standalone/cdrs_standalone.py .
```

#### Step 3: Configure Integration

Create or update your project's `.cdrs/config.yaml`:

```yaml
# .cdrs/config.yaml
version: "1.0"
project_type: "pending_changes_framework"
description: "CDRS configuration for pending changes framework"

detection:
  file_system:
    atomic_write_check: true
    syntax_validation: true
    cross_reference_check: true
  context:
    completeness_check: true
    consistency_check: true
    currency_check: true
  pending_changes:
    integrity_check: true
    dependency_check: true
    conflict_detection: true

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
    bootstrap_integration: true
    project_discovery_integration: true
    critical_operation_wrapper: true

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

#### Step 4: Integrate with Framework Operations

Add CDRS calls to your framework's critical operations:

```bash
# Example: Add to your framework's bootstrap script
echo "
# Pre-bootstrap validation
python cdrs_standalone.py detect --target=. --type=all
if [ \$? -ne 0 ]; then
    echo 'Corruption detected, attempting repair...'
    python cdrs_standalone.py repair --target=. --mode=auto
    if [ \$? -ne 0 ]; then
        echo 'Repair failed, manual intervention required'
        exit 1
    fi
fi
" >> your_framework_bootstrap.sh
```

#### Step 5: Test Integration

```bash
# Test the integrated setup
python cdrs_standalone.py detect --target=. --type=all

# Test framework integration
./your_framework_bootstrap.sh
```

## Advanced Configuration

### Custom Detection Rules

Create custom detection rules in `.cdrs/config.yaml`:

```yaml
custom_detection:
  enabled: true
  rules:
    - name: "JSON syntax validation"
      pattern: "*.json"
      validator: "json_syntax"
    - name: "YAML syntax validation"
      pattern: "*.yaml"
      validator: "yaml_syntax"
    - name: "Markdown validation"
      pattern: "*.md"
      validator: "markdown_syntax"
```

### Custom Recovery Strategies

Create custom recovery strategies:

```yaml
custom_recovery:
  enabled: true
  strategies:
    - name: "checkpoint_restore"
      priority: 1
    - name: "file_backup_restore"
      priority: 2
```

### Performance Tuning

Optimize performance for large projects:

```yaml
performance:
  cache_detection_results: true
  cache_duration_minutes: 30
  skip_unchanged_files: true
  parallel_file_processing: true
  max_concurrent_operations: 8
  detection_timeout_seconds: 300
```

## Verification and Testing

### Basic Verification

```bash
# Verify installation
python cdrs_standalone.py --version

# Verify configuration loading
python cdrs_standalone.py detect --target=. --type=file_system --verbose

# Verify logging
tail -f .cdrs/logs/cdrs_audit.log
```

### Integration Testing

```bash
# Test all detection types
python cdrs_standalone.py detect --target=. --type=all

# Test all recovery modes
python cdrs_standalone.py repair --target=. --mode=auto
python cdrs_standalone.py repair --target=. --mode=manual
python cdrs_standalone.py repair --target=. --mode=rollback

# Test checkpoint operations
python cdrs_standalone.py checkpoint --target=. --description="Test checkpoint"
python cdrs_standalone.py list-checkpoints --target=.
```

### Automated Testing

```bash
# Run automated tests (if available)
python -m pytest tests/

# Run integration tests
python tests/test_integration.py

# Run performance tests
python tests/test_performance.py
```

## Troubleshooting

### Common Installation Issues

1. **Python Version Issues**
   ```bash
   # Check Python version
   python --version
   
   # If version is too old, install Python 3.7+
   # Download from https://python.org
   ```

2. **Missing Dependencies**
   ```bash
   # Reinstall dependencies
   pip install -r requirements.txt
   
   # Check for missing packages
   python -c "import yaml, psutil; print('All dependencies available')"
   ```

3. **Permission Issues**
   ```bash
   # Check file permissions
   ls -la cdrs_standalone.py
   
   # Fix permissions if needed
   chmod +x cdrs_standalone.py
   ```

### Common Runtime Issues

1. **Configuration Loading Issues**
   ```bash
   # Check configuration syntax
   python -c "import yaml; yaml.safe_load(open('.cdrs/config.yaml'))"
   
   # Check configuration discovery
   python cdrs_standalone.py detect --target=. --verbose
   ```

2. **Detection Failures**
   ```bash
   # Enable debug mode
   python cdrs_standalone.py detect --target=. --verbose
   
   # Check logs
   tail -f .cdrs/logs/cdrs_audit.log
   ```

3. **Recovery Failures**
   ```bash
   # Try manual recovery
   python cdrs_standalone.py repair --target=. --mode=manual
   
   # Check available checkpoints
   python cdrs_standalone.py list-checkpoints --target=.
   ```

## Post-Installation

### Setup Monitoring

```bash
# Create monitoring script
cat > monitor_cdrs.sh << 'EOF'
#!/bin/bash
# Monitor CDRS health and performance

# Check CDRS status
python cdrs_standalone.py health-check

# Check log size
LOG_SIZE=$(du -h .cdrs/logs/cdrs_audit.log | cut -f1)
echo "Log size: $LOG_SIZE"

# Check checkpoint count
CHECKPOINT_COUNT=$(ls -1 .cdrs/backups/checkpoints/ 2>/dev/null | wc -l)
echo "Checkpoint count: $CHECKPOINT_COUNT"

# Alert if issues detected
if [ $(grep -c "ERROR" .cdrs/logs/cdrs_audit.log) -gt 10 ]; then
    echo "WARNING: High error count detected"
fi
EOF

chmod +x monitor_cdrs.sh
```

### Setup Automation

```bash
# Create automated maintenance script
cat > automate_cdrs.sh << 'EOF'
#!/bin/bash
# Automated CDRS maintenance

# Daily health check
python cdrs_standalone.py detect --target=. --type=all

# Weekly checkpoint cleanup
if [ $(date +%u) -eq 7 ]; then
    python cdrs_standalone.py cleanup --target=. --keep=7
fi

# Monthly diagnostics
if [ $(date +%d) -eq 01 ]; then
    python cdrs_standalone.py diagnostics --target=.
fi
EOF

chmod +x automate_cdrs.sh
```

## Support and Maintenance

### Regular Maintenance

1. **Weekly Tasks**
   - Review audit logs
   - Clean up old checkpoints
   - Update configuration if needed

2. **Monthly Tasks**
   - Run comprehensive diagnostics
   - Update dependencies
   - Review performance metrics

3. **Quarterly Tasks**
   - Review and update documentation
   - Test recovery procedures
   - Evaluate configuration effectiveness

### Getting Help

- **Documentation**: See the README.md and docs/ directory
- **Issues**: Report problems via GitHub Issues
- **Community**: Join discussions in GitHub Discussions
- **Support**: Contact support@your-org.com

## Next Steps

After installation, consider:

1. **Customizing Configuration**: Tailor settings to your specific project needs
2. **Setting Up Monitoring**: Implement monitoring and alerting
3. **Creating Automation**: Automate regular maintenance tasks
4. **Training Team**: Ensure team members understand CDRS usage
5. **Integration**: Integrate with your existing development workflows

## Uninstallation

To remove CDRS from your project:

```bash
# Remove CDRS files
rm -rf .cdrs/
rm -f cdrs_standalone.py

# Remove from PATH (if added)
# Edit your shell configuration file and remove CDRS entries

# Clean up dependencies (optional)
pip uninstall -r requirements.txt