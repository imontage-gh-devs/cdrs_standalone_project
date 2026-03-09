#!/usr/bin/env python3
"""
Cline-specific custom detection rules
This file contains custom detection logic specific to Cline Decentralized Context
"""

import logging
import re
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

logger = logging.getLogger("CDRS")

def validate_cline_context(file_path: Path) -> Dict[str, Any]:
    """Validate Cline-specific context files"""
    issues = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for required sections in context files
        required_sections = {
            "design_principles.md": ["# Design Principles", "## Core Principles"],
            "bootstrap_instructions.md": ["# Bootstrap Instructions", "## Quick Start"],
            "change_management.md": ["# Change Management", "## Process"],
            "project_state.json": ["status", "last_updated", "version"]
        }
        
        file_name = file_path.name
        if file_name in required_sections:
            for section in required_sections[file_name]:
                if section not in content:
                    issues.append(f"Missing required section: {section}")
        
        # Check for cross-reference integrity
        if file_path.suffix == '.md':
            links = re.findall(r'\[.*?\]\((.*?)\)', content)
            for link in links:
                if link.startswith('../') or link.startswith('./'):
                    target_path = file_path.parent / link
                    if not target_path.exists():
                        issues.append(f"Broken cross-reference: {link}")
        
        # Check for Cline-specific patterns
        if file_path.suffix == '.json':
            try:
                data = json.loads(content)
                # Validate JSON structure for Cline-specific files
                if file_path.name == 'project_state.json':
                    required_fields = ['status', 'last_updated', 'version', 'project_name']
                    for field in required_fields:
                        if field not in data:
                            issues.append(f"Missing required field in project_state.json: {field}")
            except json.JSONDecodeError:
                issues.append("Invalid JSON syntax")
        
        return {
            "file": str(file_path),
            "issues": issues,
            "valid": len(issues) == 0
        }
        
    except Exception as e:
        return {
            "file": str(file_path),
            "issues": [f"Cannot validate file: {e}"],
            "valid": False
        }

def validate_cross_references(file_path: Path) -> Dict[str, Any]:
    """Validate cross-project references"""
    issues = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Look for cross-project references
        cross_refs = re.findall(r'\.\./([^/]+)/([^)]+)', content)
        
        for project_name, file_path_ref in cross_refs:
            # Check if referenced project exists
            project_path = file_path.parent.parent / project_name
            if not project_path.exists():
                issues.append(f"Referenced project does not exist: {project_name}")
            else:
                # Check if referenced file exists
                ref_file_path = project_path / file_path_ref
                if not ref_file_path.exists():
                    issues.append(f"Referenced file does not exist: {project_name}/{file_path_ref}")
        
        return {
            "file": str(file_path),
            "issues": issues,
            "valid": len(issues) == 0
        }
        
    except Exception as e:
        return {
            "file": str(file_path),
            "issues": [f"Cannot validate cross-references: {e}"],
            "valid": False
        }

def validate_memory_bank_structure(file_path: Path) -> Dict[str, Any]:
    """Validate memory bank directory structure and file organization"""
    issues = []
    
    try:
        # Check if file is in correct memory bank directory
        memory_bank_path = file_path.parent
        while memory_bank_path.name != 'memory_bank' and memory_bank_path.parent != memory_bank_path:
            memory_bank_path = memory_bank_path.parent
        
        if memory_bank_path.name != 'memory_bank':
            issues.append("File is not in memory_bank directory")
            return {
                "file": str(file_path),
                "issues": issues,
                "valid": False
            }
        
        # Check for proper directory structure
        relative_path = file_path.relative_to(memory_bank_path)
        expected_dirs = ['global_context', 'project_context', 'workflow_context', 'technical_context', 'active_context']
        
        if len(relative_path.parts) > 0:
            first_dir = relative_path.parts[0]
            if first_dir not in expected_dirs:
                issues.append(f"File in unexpected directory: {first_dir}")
        
        # Check file naming conventions
        if file_path.suffix == '.md':
            # Markdown files should have descriptive names
            if len(file_path.stem) < 3:
                issues.append("File name too short")
        
        # Check for duplicate files
        potential_duplicates = list(file_path.parent.glob(f"{file_path.stem}.*"))
        if len(potential_duplicates) > 1:
            issues.append("Potential duplicate file with different extension")
        
        return {
            "file": str(file_path),
            "issues": issues,
            "valid": len(issues) == 0
        }
        
    except Exception as e:
        return {
            "file": str(file_path),
            "issues": [f"Cannot validate memory bank structure: {e}"],
            "valid": False
        }

def validate_context_currency(file_path: Path) -> Dict[str, Any]:
    """Validate context currency and freshness"""
    issues = []
    
    try:
        # Check file modification time
        file_stat = file_path.stat()
        current_time = file_stat.st_mtime
        file_age_days = (current_time - file_stat.st_ctime) / (24 * 3600)
        
        # For context files, check if they're too old
        if file_path.suffix == '.md' and 'context' in str(file_path):
            if file_age_days > 30:  # More than 30 days old
                issues.append(f"Context file is {file_age_days:.1f} days old, may be stale")
        
        # Check for currency indicators in JSON files
        if file_path.suffix == '.json':
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                # Check for currency field
                if 'currency' in data:
                    if data['currency'] not in ['current', 'stale', 'outdated']:
                        issues.append("Invalid currency value")
                else:
                    issues.append("Missing currency field")
                
                # Check last_updated timestamp
                if 'last_updated' in data:
                    last_updated = data['last_updated']
                    time_diff = current_time - last_updated
                    if time_diff > 7 * 24 * 3600:  # More than 7 days
                        issues.append(f"Context last updated {time_diff / (24 * 3600):.1f} days ago")
                
            except json.JSONDecodeError:
                issues.append("Invalid JSON syntax")
        
        return {
            "file": str(file_path),
            "issues": issues,
            "valid": len(issues) == 0
        }
        
    except Exception as e:
        return {
            "file": str(file_path),
            "issues": [f"Cannot validate context currency: {e}"],
            "valid": False
        }

def validate_pending_changes_integrity(file_path: Path) -> Dict[str, Any]:
    """Validate pending changes file integrity"""
    issues = []
    
    try:
        # Only validate files in pending_changes directory
        if 'pending_changes' not in str(file_path):
            return {
                "file": str(file_path),
                "issues": [],
                "valid": True
            }
        
        if file_path.suffix == '.json':
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                # Validate pending changes structure
                required_fields = ['change_id', 'timestamp', 'operation', 'target_file', 'description']
                for field in required_fields:
                    if field not in data:
                        issues.append(f"Missing required field: {field}")
                
                # Validate operation type
                if 'operation' in data:
                    valid_operations = ['create', 'update', 'delete', 'move']
                    if data['operation'] not in valid_operations:
                        issues.append(f"Invalid operation type: {data['operation']}")
                
                # Validate timestamp
                if 'timestamp' in data:
                    try:
                        float(data['timestamp'])
                    except ValueError:
                        issues.append("Invalid timestamp format")
                
            except json.JSONDecodeError:
                issues.append("Invalid JSON syntax in pending changes file")
        
        return {
            "file": str(file_path),
            "issues": issues,
            "valid": len(issues) == 0
        }
        
    except Exception as e:
        return {
            "file": str(file_path),
            "issues": [f"Cannot validate pending changes: {e}"],
            "valid": False
        }

def validate_file_permissions(file_path: Path) -> Dict[str, Any]:
    """Validate file permissions for Cline project files"""
    issues = []
    
    try:
        # Check if file is readable and writable
        if not file_path.exists():
            issues.append("File does not exist")
            return {
                "file": str(file_path),
                "issues": issues,
                "valid": False
            }
        
        # Check file permissions
        import stat
        file_stat = file_path.stat()
        mode = file_stat.st_mode
        
        # For markdown files, should be readable and writable
        if file_path.suffix == '.md':
            if not (mode & stat.S_IRUSR):
                issues.append("File is not readable")
            if not (mode & stat.S_IWUSR):
                issues.append("File is not writable")
        
        # Check for executable permissions (should not be executable for content files)
        if file_path.suffix in ['.md', '.json', '.yaml', '.yml']:
            if mode & stat.S_IXUSR:
                issues.append("Content file should not be executable")
        
        return {
            "file": str(file_path),
            "issues": issues,
            "valid": len(issues) == 0
        }
        
    except Exception as e:
        return {
            "file": str(file_path),
            "issues": [f"Cannot validate file permissions: {e}"],
            "valid": False
        }

def validate_context_dependencies(file_path: Path) -> Dict[str, Any]:
    """Validate context file dependencies and relationships"""
    issues = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for dependency declarations
        dependency_pattern = r'<!--\s*DEPENDS_ON:\s*([^>]+)\s*-->'
        dependencies = re.findall(dependency_pattern, content)
        
        for dep in dependencies:
            dep_path = file_path.parent / dep.strip()
            if not dep_path.exists():
                issues.append(f"Missing dependency: {dep}")
        
        # Check for circular dependencies (simplified check)
        if file_path.suffix == '.md':
            # Look for self-references that might indicate circular dependencies
            file_name = file_path.stem
            if f"[{file_name}]" in content or f"({file_name}" in content:
                # This is a simplified check - real circular dependency detection
                # would require parsing the entire dependency graph
                pass
        
        # Validate cross-context references
        cross_context_refs = re.findall(r'\[.*?\]\(([^)]*memory_bank[^)]*)\)', content)
        for ref in cross_context_refs:
            ref_path = file_path.parent / ref
            if not ref_path.exists():
                issues.append(f"Broken cross-context reference: {ref}")
        
        return {
            "file": str(file_path),
            "issues": issues,
            "valid": len(issues) == 0
        }
        
    except Exception as e:
        return {
            "file": str(file_path),
            "issues": [f"Cannot validate context dependencies: {e}"],
            "valid": False
        }

# Registry of custom detection functions
CUSTOM_DETECTION_RULES = {
    "cline_context_validation": validate_cline_context,
    "cross_project_references": validate_cross_references,
    "memory_bank_structure": validate_memory_bank_structure,
    "context_currency": validate_context_currency,
    "pending_changes_integrity": validate_pending_changes_integrity,
    "file_permissions": validate_file_permissions,
    "context_dependencies": validate_context_dependencies
}

def get_custom_detection_rules() -> Dict[str, callable]:
    """Get all custom detection rules"""
    return CUSTOM_DETECTION_RULES

def run_custom_detection(rule_name: str, file_path: Path) -> Dict[str, Any]:
    """Run a specific custom detection rule"""
    if rule_name not in CUSTOM_DETECTION_RULES:
        return {
            "file": str(file_path),
            "issues": [f"Unknown detection rule: {rule_name}"],
            "valid": False
        }
    
    try:
        detection_func = CUSTOM_DETECTION_RULES[rule_name]
        return detection_func(file_path)
    except Exception as e:
        return {
            "file": str(file_path),
            "issues": [f"Detection rule failed: {e}"],
            "valid": False
        }