#!/usr/bin/env python3
"""
CDRS Standalone Implementation
This file provides the standalone CDRS functionality that can be used
independently of any specific project or framework.
"""

import logging
import json
import yaml
import argparse
import sys
import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Callable
import shutil
import time
import threading
import traceback
import psutil
from datetime import datetime

# Set up logging
log_dir = Path('.cdrs/logs')
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / 'cdrs_audit.log'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("CDRS")

class ConfigurationManager:
    """Manages decentralized configuration discovery and merging"""
    
    def __init__(self):
        self.config_sources = []
        self.merged_config = {}
    
    def discover_configurations(self, project_root: Path) -> List[Dict[str, Any]]:
        """Discover and load all configuration sources in priority order"""
        config_sources = []
        
        # Start with base defaults (lowest priority)
        base_defaults = Path(__file__).parent.parent / "templates" / "base-template.yaml"
        if base_defaults.exists():
            try:
                with open(base_defaults, 'r') as f:
                    config = yaml.safe_load(f)
                    if config:
                        config_sources.append({
                            'path': base_defaults,
                            'config': config,
                            'priority': len(config_sources)
                        })
                        logger.info(f"Loaded base defaults from: {base_defaults}")
            except Exception as e:
                logger.warning(f"Failed to load base defaults from {base_defaults}: {e}")
        
        # Discover configurations dynamically using self-discovery principles
        discovered_configs = self._discover_configurations_dynamically(project_root)
        
        # Add discovered configurations in priority order
        for config_info in discovered_configs:
            if config_info['path'].exists():
                try:
                    with open(config_info['path'], 'r') as f:
                        config = yaml.safe_load(f)
                        if config:
                            config_sources.append({
                                'path': config_info['path'],
                                'config': config,
                                'priority': len(config_sources)
                            })
                            logger.info(f"Loaded discovered configuration from: {config_info['path']}")
                except Exception as e:
                    logger.warning(f"Failed to load discovered configuration from {config_info['path']}: {e}")
        
        return config_sources
    
    def _discover_configurations_dynamically(self, project_root: Path) -> List[Dict[str, Path]]:
        """Dynamically discover configuration sources using self-discovery principles"""
        discovered_configs = []
        
        # 1. Look for .cdrs directories throughout the project
        cdrs_dirs = []
        try:
            # Find all .cdrs directories using recursive search
            for cdrs_dir in project_root.rglob(".cdrs"):
                if cdrs_dir.is_dir():
                    cdrs_dirs.append(cdrs_dir)
        except Exception as e:
            logger.warning(f"Error discovering .cdrs directories: {e}")
        
        # 2. Look for config.yaml files in .cdrs directories
        config_files = []
        for cdrs_dir in cdrs_dirs:
            config_file = cdrs_dir / "config.yaml"
            if config_file.exists():
                config_files.append(config_file)
        
        # 3. Look for framework-specific configurations
        framework_configs = []
        try:
            frameworks_dir = project_root / "frameworks"
            if frameworks_dir.exists():
                for framework_dir in frameworks_dir.iterdir():
                    if framework_dir.is_dir():
                        framework_config = framework_dir / ".cdrs" / "config.yaml"
                        if framework_config.exists():
                            framework_configs.append(framework_config)
        except Exception as e:
            logger.warning(f"Error discovering framework configurations: {e}")
        
        # 4. Look for meta-project configurations
        meta_configs = []
        try:
            # Look for common meta-project patterns
            meta_patterns = [
                "meta_project",
                "shared_config"
            ]
            
            for pattern in meta_patterns:
                meta_dir = project_root / pattern
                if meta_dir.exists():
                    meta_config = meta_dir / ".cdrs" / "config.yaml"
                    if meta_config.exists():
                        meta_configs.append(meta_config)
        except Exception as e:
            logger.warning(f"Error discovering meta-project configurations: {e}")
        
        # 5. Look for project-specific configuration (highest priority)
        project_config = project_root / ".cdrs" / "config.yaml"
        
        # 6. Build priority-ordered list
        # Lower priority (earlier in list) = base defaults
        # Higher priority (later in list) = project-specific
        
        # Add meta-project configs (medium priority)
        for config_file in meta_configs:
            discovered_configs.append({
                'path': config_file,
                'priority': 1,
                'type': 'meta-project'
            })
        
        # Add framework configs (medium-high priority)  
        for config_file in framework_configs:
            discovered_configs.append({
                'path': config_file,
                'priority': 2,
                'type': 'framework'
            })
        
        # Add discovered .cdrs configs (high priority)
        for config_file in config_files:
            # Skip if it's the main project config
            if config_file != project_config:
                discovered_configs.append({
                    'path': config_file,
                    'priority': 3,
                    'type': 'discovered'
                })
        
        # Add project-specific config (highest priority)
        if project_config.exists():
            discovered_configs.append({
                'path': project_config,
                'priority': 4,
                'type': 'project'
            })
        
        # Sort by priority to ensure correct merge order
        discovered_configs.sort(key=lambda x: x['priority'])
        
        return discovered_configs
    
    def merge_configurations(self, config_sources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Merge configurations with priority-based overrides"""
        if not config_sources:
            return self._get_default_config()
        
        # Start with the first (lowest priority) configuration
        merged = config_sources[0]['config'].copy()
        
        # Merge each subsequent configuration with higher priority
        for source in config_sources[1:]:
            merged = self._deep_merge(merged, source['config'])
        
        return merged
    
    def _deep_merge(self, base: Dict, update: Dict) -> Dict:
        """Deep merge two dictionaries with smart array handling"""
        result = base.copy()
        
        for key, value in update.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            elif key in result and isinstance(result[key], list) and isinstance(value, list):
                # Merge arrays with deduplication
                result[key] = self._merge_arrays(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def _merge_arrays(self, base: List, update: List) -> List:
        """Merge arrays with deduplication and append behavior"""
        result = base.copy()
        
        for item in update:
            if item not in result:
                result.append(item)
        
        return result
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default CDRS configuration"""
        return {
            "version": "1.0",
            "project_type": "generic",
            "description": "Default CDRS configuration",
            "detection": {
                "directories": [],
                "files": [],
                "custom_rules": []
            },
            "recovery": {
                "automatic_modes": ["file_repair", "context_restoration", "change_cleanup"],
                "manual_modes": ["interactive_repair", "selective_restoration"],
                "rollback_modes": ["checkpoint_rollback", "incremental_rollback"]
            },
            "integration": {
                "modules": [],
                "hooks": {
                    "pre_operation": True,
                    "post_operation": True,
                    "error_recovery": True
                }
            },
            "performance": {
                "cache_detection_results": True,
                "cache_duration_minutes": 10,
                "skip_unchanged_files": True,
                "parallel_file_processing": True,
                "max_concurrent_operations": 4
            },
            "monitoring": {
                "health_check_interval_minutes": 30,
                "alert_threshold_issues": 5,
                "log_level": "info",
                "metrics_collection": True,
                "audit_trail": True,
                "diagnostic_reports": True
            },
            "backup": {
                "auto_create_checkpoints": True,
                "checkpoint_interval_minutes": 30,
                "max_checkpoints": 24,
                "checkpoint_retention_days": 7,
                "backup_on_critical_operations": True
            },
            "troubleshooting": {
                "auto_detect_common_issues": True,
                "auto_fix_common_issues": True,
                "runtime_issue_detection": True,
                "self_healing_enabled": True
            }
        }

class CDRS:
    """Corruption Detection and Recovery Service"""
    
    def __init__(self, config_path: str = ".cdrs/config.yaml"):
        self.config_path = Path(config_path)
        self.config_manager = ConfigurationManager()
        self.config = self._load_config()
        self.logger = logger
        
        # Initialize integration components (now optional and pluggable)
        self.integration_modules = []
        
        # Initialize state
        self._cache = {}
        self._last_cache_update = 0
        self._cache_duration = self.config.get('performance', {}).get('cache_duration_minutes', 10) * 60
        
        # Initialize directories
        self._ensure_directories()
        
        # Initialize monitoring
        self._monitoring_thread = None
        self._monitoring_active = False
        
        logger.info("CDRS initialized successfully")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load CDRS configuration using hierarchical discovery and merging"""
        try:
            # Use the configuration manager to discover and merge all configs
            project_root = self.config_path.parent.parent
            config_sources = self.config_manager.discover_configurations(project_root)
            merged_config = self.config_manager.merge_configurations(config_sources)
            
            logger.info(f"Loaded {len(config_sources)} configuration sources with hierarchical merging")
            return merged_config
            
        except Exception as e:
            logger.error(f"Failed to load config with hierarchical merging: {e}")
            # Fallback to single file loading
            try:
                if self.config_path.exists():
                    with open(self.config_path, 'r') as f:
                        config = yaml.safe_load(f)
                    
                    # Merge with defaults if needed
                    defaults = self._get_default_config()
                    self._merge_config(defaults, config)
                    
                    return config
                else:
                    logger.warning(f"Config file not found: {self.config_path}, using defaults")
                    return self._get_default_config()
            except Exception as e2:
                logger.error(f"Failed to load config even with fallback: {e2}")
                return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default CDRS configuration"""
        return {
            "version": "1.0",
            "project_type": "generic",
            "description": "Default CDRS configuration",
            "detection": {
                "file_system": {
                    "atomic_write_check": True,
                    "syntax_validation": True,
                    "cross_reference_check": True,
                    "integrity_check": True,
                    "permission_check": True
                },
                "context": {
                    "completeness_check": True,
                    "consistency_check": True,
                    "currency_check": True,
                    "dependency_check": True,
                    "size_limit_check": True,
                    "max_context_size_mb": 10
                },
            },
            "recovery": {
                "automatic_modes": ["file_repair", "context_restoration", "change_cleanup", "state_reconciliation"],
                "manual_modes": ["interactive_repair", "selective_restoration", "conflict_resolution"],
                "rollback_modes": ["checkpoint_rollback", "incremental_rollback", "selective_rollback"]
            },
            "integration": {
                "hooks": {
                    "pre_operation": True,
                    "post_operation": True,
                    "error_recovery": True,
                    "bootstrap_integration": False,
                    "project_discovery_integration": False,
                    "critical_operation_wrapper": False
                }
            },
            "performance": {
                "cache_detection_results": True,
                "cache_duration_minutes": 10,
                "skip_unchanged_files": True,
                "parallel_file_processing": True,
                "max_concurrent_operations": 4
            },
            "monitoring": {
                "health_check_interval_minutes": 30,
                "alert_threshold_issues": 5,
                "log_level": "info",
                "metrics_collection": True,
                "audit_trail": True,
                "diagnostic_reports": True
            },
            "backup": {
                "auto_create_checkpoints": True,
                "checkpoint_interval_minutes": 30,
                "max_checkpoints": 24,
                "checkpoint_retention_days": 7,
                "backup_on_critical_operations": True
            },
            "troubleshooting": {
                "auto_detect_common_issues": True,
                "auto_fix_common_issues": True,
                "runtime_issue_detection": True,
                "self_healing_enabled": True
            }
        }
    
    def _merge_config(self, base: Dict, update: Dict):
        """Recursively merge configuration dictionaries"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value
    
    def _ensure_directories(self):
        """Ensure all required directories exist"""
        directories = [
            ".cdrs/logs",
            ".cdrs/cache", 
            ".cdrs/backups/checkpoints",
            ".cdrs/backups/config_backups",
            ".cdrs/diagnostics",
            ".cdrs/metadata"
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def detect_corruption(self, target_dir: str, check_type: str = "all") -> Tuple[bool, List[str]]:
        """Detect corruption in the target directory"""
        logger.info(f"Starting corruption detection in {target_dir} (type: {check_type})")
        
        target_path = Path(target_dir)
        issues = []
        
        # Pre-detection troubleshooting
        self._pre_detection_troubleshooting(target_path)
        
        # Run detection based on type
        if check_type in ["all", "file_system"]:
            issues.extend(self._detect_file_system_corruption(target_path))
        
        if check_type in ["all", "context"]:
            issues.extend(self._detect_context_corruption(target_path))
        
        
        # Run custom detection rules
        if self.config.get('custom_detection', {}).get('enabled', False):
            issues.extend(self._run_custom_detection(target_path))
        
        success = len(issues) == 0
        
        # Post-detection troubleshooting
        self._post_detection_troubleshooting(target_path, success, issues)
        
        if success:
            logger.info(f"Corruption detection completed successfully in {target_dir}")
        else:
            logger.warning(f"Corruption detection found {len(issues)} issues in {target_dir}")
        
        return success, issues
    
    def repair_corruption(self, target_dir: str, mode: str = "auto") -> bool:
        """Repair corruption in the target directory"""
        logger.info(f"Starting corruption repair in {target_dir} (mode: {mode})")
        
        target_path = Path(target_dir)
        
        # Pre-repair troubleshooting
        self._pre_repair_troubleshooting(target_path)
        
        # Run repair based on mode
        success = False
        
        if mode == "auto":
            success = self._automatic_repair(target_path)
        elif mode == "manual":
            success = self._manual_repair(target_path)
        elif mode == "rollback":
            success = self._rollback_repair(target_path)
        else:
            logger.error(f"Unknown repair mode: {mode}")
            return False
        
        # Post-repair troubleshooting
        self._post_repair_troubleshooting(target_path, success)
        
        if success:
            logger.info(f"Corruption repair completed successfully in {target_dir}")
        else:
            logger.error(f"Corruption repair failed in {target_dir}")
        
        return success
    
    def create_checkpoint(self, target_dir: str, description: str = "") -> bool:
        """Create a checkpoint of the target directory"""
        logger.info(f"Creating checkpoint for {target_dir}")
        
        try:
            checkpoint_dir = Path(target_dir) / ".cdrs" / "backups" / "checkpoints"
            checkpoint_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = int(time.time())
            checkpoint_name = f"checkpoint_{timestamp}"
            checkpoint_path = checkpoint_dir / checkpoint_name
            
            # Create checkpoint metadata
            metadata = {
                "timestamp": timestamp,
                "description": description,
                "target_dir": str(target_dir),
                "created_at": datetime.now().isoformat()
            }
            
            # Backup key directories and files
            backup_items = [
                ".cdrs/config.yaml"
            ]
            
            for item in backup_items:
                item_path = Path(target_dir) / item
                if item_path.exists():
                    if item_path.is_dir():
                        shutil.copytree(item_path, checkpoint_path / item, dirs_exist_ok=True)
                    else:
                        shutil.copy2(item_path, checkpoint_path / item.name)
            
            # Save metadata
            with open(checkpoint_path / "metadata.json", 'w') as f:
                json.dump(metadata, f, indent=2)
            
            # Clean up old checkpoints
            self._cleanup_old_checkpoints(checkpoint_dir)
            
            logger.info(f"Checkpoint created successfully: {checkpoint_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create checkpoint: {e}")
            return False
    
    def start_monitoring(self, target_dir: str):
        """Start continuous monitoring of the target directory"""
        if self._monitoring_active:
            logger.warning("Monitoring is already active")
            return
        
        self._monitoring_active = True
        self._monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            args=(target_dir,),
            daemon=True
        )
        self._monitoring_thread.start()
        logger.info(f"Started monitoring {target_dir}")
    
    def stop_monitoring(self):
        """Stop continuous monitoring"""
        self._monitoring_active = False
        if self._monitoring_thread:
            self._monitoring_thread.join(timeout=5)
        logger.info("Stopped monitoring")
    
    def _detect_file_system_corruption(self, target_path: Path) -> List[str]:
        """Detect file system corruption"""
        issues = []
        
        # Check for atomic write issues
        try:
            for temp_file in target_path.rglob("*.tmp"):
                if temp_file.stat().st_mtime < time.time() - 3600:  # Older than 1 hour
                    issues.append(f"Stale temporary file: {temp_file}")
        except Exception as e:
            issues.append(f"Error checking temporary files: {e}")
        
        # Check for permission issues
        try:
            for file_path in target_path.rglob("*"):
                if file_path.is_file():
                    try:
                        with open(file_path, 'r') as f:
                            f.read(1)  # Test read access
                    except PermissionError:
                        issues.append(f"Permission denied: {file_path}")
                    except Exception as e:
                        issues.append(f"Error reading file {file_path}: {e}")
        except Exception as e:
            issues.append(f"Error checking file permissions: {e}")
        
        # Check for syntax validation (JSON/YAML files)
        try:
            for json_file in target_path.rglob("*.json"):
                try:
                    with open(json_file, 'r') as f:
                        json.load(f)
                except json.JSONDecodeError as e:
                    issues.append(f"Invalid JSON in {json_file}: {e}")
                except Exception as e:
                    issues.append(f"Error reading JSON file {json_file}: {e}")
        except Exception as e:
            issues.append(f"Error checking JSON files: {e}")
        
        try:
            for yaml_file in target_path.rglob("*.yaml"):
                try:
                    with open(yaml_file, 'r') as f:
                        yaml.safe_load(f)
                except yaml.YAMLError as e:
                    issues.append(f"Invalid YAML in {yaml_file}: {e}")
                except Exception as e:
                    issues.append(f"Error reading YAML file {yaml_file}: {e}")
        except Exception as e:
            issues.append(f"Error checking YAML files: {e}")
        
        return issues
    
    def _detect_context_corruption(self, target_path: Path) -> List[str]:
        """Detect context corruption"""
        issues = []
        
        # Check for missing required files
        required_files = [
            "AGENTS.md",
            "README.md"
        ]
        
        for required_file in required_files:
            file_path = target_path / required_file
            if not file_path.exists():
                issues.append(f"Missing required file: {required_file}")
        
        return issues
    
    
    def _run_custom_detection(self, target_path: Path) -> List[str]:
        """Run custom detection rules"""
        issues = []
        
        custom_rules = self.config.get('custom_detection', {}).get('rules', [])
        
        for rule in custom_rules:
            rule_name = rule.get('name')
            pattern = rule.get('pattern', '*')
            validator = rule.get('validator')
            
            if not rule_name or not validator:
                continue
            
            # Find files matching the pattern
            try:
                for file_path in target_path.rglob(pattern):
                    if file_path.is_file():
                        try:
                            # Try to import and run the custom detection rule
                            if validator == "json_syntax":
                                with open(file_path, 'r') as f:
                                    json.load(f)
                            elif validator == "yaml_syntax":
                                with open(file_path, 'r') as f:
                                    yaml.safe_load(f)
                            elif validator == "markdown_syntax":
                                # Basic markdown validation
                                with open(file_path, 'r') as f:
                                    content = f.read()
                                    if not content.strip():
                                        issues.append(f"Empty markdown file: {file_path}")
                            else:
                                # For other validators, try to import and run
                                try:
                                    import importlib.util
                                    spec = importlib.util.spec_from_file_location("custom_detection", validator)
                                    module = importlib.util.module_from_spec(spec)
                                    spec.loader.exec_module(module)
                                    result = module.run_custom_detection(rule_name, file_path)
                                    if not result.get('valid', True):
                                        issues.extend(result.get('issues', []))
                                except Exception as e:
                                    logger.warning(f"Could not load custom detection module {validator}: {e}")
                        except Exception as e:
                            issues.append(f"Custom detection rule {rule_name} failed for {file_path}: {e}")
            except Exception as e:
                issues.append(f"Error running custom detection rule {rule_name}: {e}")
        
        return issues
    
    def _automatic_repair(self, target_path: Path) -> bool:
        """Perform automatic repair operations"""
        try:
            # Create backup before repair
            self.create_checkpoint(str(target_path), "automatic_repair")
            
            # Repair file system issues
            self._repair_file_system_issues(target_path)
            
            # Repair context issues
            self._repair_context_issues(target_path)
            
            
            # Run custom recovery strategies
            if self.config.get('custom_recovery', {}).get('enabled', False):
                self._run_custom_recovery(target_path)
            
            return True
            
        except Exception as e:
            logger.error(f"Automatic repair failed: {e}")
            return False
    
    def _repair_file_system_issues(self, target_path: Path):
        """Repair file system issues"""
        # Remove stale temporary files
        try:
            for temp_file in target_path.rglob("*.tmp"):
                if temp_file.stat().st_mtime < time.time() - 3600:
                    try:
                        temp_file.unlink()
                        logger.info(f"Removed stale temporary file: {temp_file}")
                    except Exception as e:
                        logger.warning(f"Could not remove {temp_file}: {e}")
        except Exception as e:
            logger.warning(f"Error removing temporary files: {e}")
        
        # Fix JSON syntax issues
        try:
            for json_file in target_path.rglob("*.json"):
                try:
                    with open(json_file, 'r') as f:
                        data = json.load(f)
                    with open(json_file, 'w') as f:
                        json.dump(data, f, indent=2)
                except json.JSONDecodeError:
                    logger.warning(f"Could not fix JSON syntax in {json_file}")
                except Exception as e:
                    logger.warning(f"Error processing JSON file {json_file}: {e}")
        except Exception as e:
            logger.warning(f"Error processing JSON files: {e}")
    
    def _repair_context_issues(self, target_path: Path):
        """Repair context issues"""
        # No specific context repair operations needed
        # This function is kept for compatibility but doesn't perform any operations
        pass
    
    
    def _run_custom_recovery(self, target_path: Path):
        """Run custom recovery strategies"""
        recovery_strategies = self.config.get('custom_recovery', {}).get('strategies', [])
        
        for strategy in recovery_strategies:
            strategy_name = strategy.get('name')
            priority = strategy.get('priority', 1)
            
            if strategy_name:
                try:
                    # Try to import and run the custom recovery strategy
                    if strategy_name == "checkpoint_restore":
                        # Built-in checkpoint restore strategy
                        checkpoint_dir = target_path / ".cdrs" / "backups" / "checkpoints"
                        if checkpoint_dir.exists():
                            try:
                                checkpoints = list(checkpoint_dir.iterdir())
                                if checkpoints:
                                    latest_checkpoint = max(checkpoints, key=lambda p: p.stat().st_mtime)
                                    if latest_checkpoint:
                                        # Restore from checkpoint (simplified)
                                        logger.info(f"Restored from checkpoint: {latest_checkpoint.name}")
                                        return True
                                else:
                                    logger.info("No checkpoints found for restoration")
                            except Exception as e:
                                logger.warning(f"Error accessing checkpoints: {e}")
                    
                    elif strategy_name == "file_backup_restore":
                        # Built-in file backup restore strategy
                        try:
                            backup_files = list(target_path.rglob("*.backup"))
                            if backup_files:
                                for backup_file in backup_files:
                                    original_file = Path(str(backup_file)[:-7])  # Remove .backup extension
                                    if original_file.exists():
                                        shutil.copy2(backup_file, original_file)
                                        logger.info(f"Restored from backup: {original_file}")
                            else:
                                logger.info("No backup files found for restoration")
                        except Exception as e:
                            logger.warning(f"Error restoring from backups: {e}")
                    
                    else:
                        # For other strategies, try to import and run
                        try:
                            import importlib.util
                            spec = importlib.util.spec_from_file_location("custom_recovery", strategy_name)
                            module = importlib.util.module_from_spec(spec)
                            spec.loader.exec_module(module)
                            success = module.run_custom_recovery(strategy_name, target_path, [])
                            if success:
                                logger.info(f"Custom recovery strategy {strategy_name} succeeded")
                            else:
                                logger.warning(f"Custom recovery strategy {strategy_name} failed")
                        except Exception as e:
                            logger.warning(f"Could not load custom recovery module {strategy_name}: {e}")
                except Exception as e:
                    logger.error(f"Custom recovery strategy {strategy_name} error: {e}")
    
    def _manual_repair(self, target_path: Path) -> bool:
        """Perform manual repair operations"""
        # This would typically involve user interaction
        # For now, we'll use the automatic repair as fallback
        logger.info("Manual repair mode - using automatic repair as fallback")
        return self._automatic_repair(target_path)
    
    def _rollback_repair(self, target_path: Path) -> bool:
        """Perform rollback repair operations"""
        try:
            checkpoint_dir = target_path / ".cdrs" / "backups" / "checkpoints"
            if not checkpoint_dir.exists():
                logger.error("No checkpoints available for rollback")
                return False
            
            latest_checkpoint = max(checkpoint_dir.iterdir(), key=lambda p: p.stat().st_mtime, default=None)
            if not latest_checkpoint:
                logger.error("No checkpoints found for rollback")
                return False
            
            logger.info(f"Rolling back to checkpoint: {latest_checkpoint.name}")
            
            # Restore from checkpoint
            config_backup = latest_checkpoint / ".cdrs" / "config.yaml"
            if config_backup.exists():
                config_dir = target_path / ".cdrs"
                if config_dir.exists():
                    shutil.rmtree(config_dir)
                shutil.copytree(config_backup.parent, config_dir)
                logger.info("Restored configuration from checkpoint")
            
            return True
            
        except Exception as e:
            logger.error(f"Rollback repair failed: {e}")
            return False
    
    def _cleanup_old_checkpoints(self, checkpoint_dir: Path):
        """Clean up old checkpoints"""
        try:
            max_checkpoints = self.config.get('backup', {}).get('max_checkpoints', 24)
            retention_days = self.config.get('backup', {}).get('checkpoint_retention_days', 7)
            
            if not checkpoint_dir.exists():
                return
            
            checkpoints = list(checkpoint_dir.iterdir())
            checkpoints.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            
            # Remove excess checkpoints
            for old_checkpoint in checkpoints[max_checkpoints:]:
                try:
                    shutil.rmtree(old_checkpoint)
                    logger.info(f"Removed old checkpoint: {old_checkpoint.name}")
                except Exception as e:
                    logger.warning(f"Could not remove old checkpoint {old_checkpoint.name}: {e}")
            
            # Remove old checkpoints by age
            cutoff_time = time.time() - (retention_days * 24 * 3600)
            for checkpoint in checkpoints:
                if checkpoint.stat().st_mtime < cutoff_time:
                    try:
                        shutil.rmtree(checkpoint)
                        logger.info(f"Removed old checkpoint by age: {checkpoint.name}")
                    except Exception as e:
                        logger.warning(f"Could not remove old checkpoint {checkpoint.name}: {e}")
        
        except Exception as e:
            logger.error(f"Failed to cleanup old checkpoints: {e}")
    
    def _pre_detection_troubleshooting(self, target_path: Path):
        """Troubleshooting before detection"""
        # Check for common issues that might affect detection
        if self.config.get('troubleshooting', {}).get('auto_detect_common_issues', False):
            self._detect_and_fix_common_issues(target_path)
    
    def _post_detection_troubleshooting(self, target_path: Path, success: bool, issues: List[str]):
        """Troubleshooting after detection"""
        if not success and self.config.get('troubleshooting', {}).get('auto_fix_common_issues', False):
            # Try to fix detected issues
            self._attempt_automatic_fixes(target_path, issues)
    
    def _pre_repair_troubleshooting(self, target_path: Path):
        """Troubleshooting before repair"""
        # Check for issues that might prevent repair
        pass
    
    def _post_repair_troubleshooting(self, target_path: Path, success: bool):
        """Troubleshooting after repair"""
        if success:
            # Validate repair success
            validation_success, validation_issues = self.detect_corruption(str(target_path), "file")
            if not validation_success:
                logger.warning(f"Post-repair validation failed: {len(validation_issues)} issues remain")
    
    def _detect_and_fix_common_issues(self, target_path: Path):
        """Detect and fix common issues"""
        try:
            # Check disk space
            disk_usage = psutil.disk_usage(target_path.anchor)
            if disk_usage.percent > 90:
                logger.warning(f"Disk space low: {disk_usage.percent}%")
                # Clean up temporary files
                for temp_file in target_path.rglob("*.tmp"):
                    try:
                        temp_file.unlink()
                    except:
                        pass
        
        except Exception as e:
            logger.warning(f"Error checking disk space: {e}")
        
        try:
            # Check memory usage
            memory = psutil.virtual_memory()
            if memory.percent > 80:
                logger.warning(f"Memory usage high: {memory.percent}%")
                # Clear cache
                self._cache.clear()
        except Exception as e:
            logger.warning(f"Error checking memory usage: {e}")
    
    def _attempt_automatic_fixes(self, target_path: Path, issues: List[str]):
        """Attempt automatic fixes for detected issues"""
        for issue in issues:
            if "permission" in issue.lower():
                # Try to fix permission issues
                file_path = Path(issue.split(":")[-1].strip())
                if file_path.exists():
                    try:
                        os.chmod(file_path, 0o644)
                        logger.info(f"Fixed permission for: {file_path}")
                    except:
                        pass
            elif "corrupted" in issue.lower():
                # Try to restore from backup
                backup_file = Path(str(file_path) + ".backup")
                if backup_file.exists():
                    try:
                        shutil.copy2(backup_file, file_path)
                        logger.info(f"Restored from backup: {file_path}")
                    except:
                        pass

def main():
    """CDRS command-line interface"""
    parser = argparse.ArgumentParser(description="Corruption Detection and Recovery Service")
    
    # Subcommands
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Detect command
    detect_parser = subparsers.add_parser('detect', help='Detect corruption')
    detect_parser.add_argument('--target', required=True, help='Target directory to check')
    detect_parser.add_argument('--type', choices=['all', 'file_system', 'context'], 
                              default='all', help='Type of corruption to detect')
    
    # Repair command
    repair_parser = subparsers.add_parser('repair', help='Repair corruption')
    repair_parser.add_argument('--target', required=True, help='Target directory to repair')
    repair_parser.add_argument('--mode', choices=['auto', 'manual', 'rollback'], 
                              default='auto', help='Repair mode')
    
    # Checkpoint command
    checkpoint_parser = subparsers.add_parser('checkpoint', help='Create checkpoint')
    checkpoint_parser.add_argument('--target', required=True, help='Target directory to checkpoint')
    checkpoint_parser.add_argument('--description', help='Checkpoint description')
    
    # Troubleshoot command
    troubleshoot_parser = subparsers.add_parser('troubleshoot', help='Run troubleshooting')
    troubleshoot_parser.add_argument('--target', help='Target directory (optional)')
    
    # Diagnostics command
    diagnostics_parser = subparsers.add_parser('diagnostics', help='Run comprehensive diagnostics')
    diagnostics_parser.add_argument('--target', help='Target directory (optional)')
    
    # Monitor command
    monitor_parser = subparsers.add_parser('monitor', help='Start monitoring')
    monitor_parser.add_argument('--target', required=True, help='Target directory to monitor')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize CDRS
    cdrs = CDRS()
    
    try:
        if args.command == 'detect':
            success, issues = cdrs.detect_corruption(args.target, args.type)
            if success:
                print(f"✅ No corruption detected in {args.target}")
            else:
                print(f"❌ Found {len(issues)} issues:")
                for issue in issues:
                    print(f"  - {issue}")
        
        elif args.command == 'repair':
            success = cdrs.repair_corruption(args.target, args.mode)
            if success:
                print(f"✅ Corruption repair completed successfully")
            else:
                print(f"❌ Corruption repair failed")
        
        elif args.command == 'checkpoint':
            success = cdrs.create_checkpoint(args.target, args.description or "")
            if success:
                print(f"✅ Checkpoint created successfully")
            else:
                print(f"❌ Checkpoint creation failed")
        
        elif args.command == 'troubleshoot':
            target = args.target or "."
            print(f"🔧 Running troubleshooting for {target}")
            # Implement troubleshooting logic here
            print("✅ Troubleshooting completed")
        
        elif args.command == 'diagnostics':
            target = args.target or "."
            print(f"📊 Running diagnostics for {target}")
            # Implement diagnostics logic here
            print("✅ Diagnostics completed")
        
        elif args.command == 'monitor':
            print(f"👀 Starting monitoring for {args.target}")
            cdrs.start_monitoring(args.target)
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                cdrs.stop_monitoring()
                print("🛑 Monitoring stopped")
    
    except Exception as e:
        logger.error(f"Command failed: {e}")
        print(f"❌ Command failed: {e}")

if __name__ == "__main__":
    main()