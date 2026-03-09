#!/usr/bin/env python3
"""
Cline Decentralized Context specific integration hooks
This file contains Cline-specific integration logic for CDRS
"""

import logging
import json
import yaml
from pathlib import Path
from typing import Optional, Dict, Any, List, Callable
import shutil
import time
import traceback

logger = logging.getLogger("CDRS")

def cline_bootstrap_integration(target_dir: str) -> bool:
    """Cline-specific bootstrap integration"""
    logger.info("Running Cline-specific bootstrap integration")
    
    target_path = Path(target_dir)
    
    # Cline-specific pre-bootstrap checks
    if not _validate_cline_structure(target_path):
        logger.error("Cline project structure validation failed")
        return False
    
    # Cline-specific context validation
    if not _validate_cline_context(target_path):
        logger.error("Cline context validation failed")
        return False
    
    # Cline-specific memory bank validation
    if not _validate_memory_bank(target_path):
        logger.error("Memory bank validation failed")
        return False
    
    logger.info("Cline bootstrap integration successful")
    return True

def cline_project_discovery_integration(project_path: str) -> bool:
    """Cline-specific project discovery integration"""
    logger.info(f"Validating discovered Cline project: {project_path}")
    
    project_path = Path(project_path)
    
    # Check if this is actually a Cline project
    if not _is_cline_project(project_path):
        logger.info(f"{project_path} is not a Cline project, skipping CDRS validation")
        return True  # Not a Cline project, so no CDRS validation needed
    
    # Validate Cline project structure
    if not _validate_cline_structure(project_path):
        logger.error(f"Cline project structure invalid: {project_path}")
        return False
    
    # Validate Cline context files
    if not _validate_cline_context(project_path):
        logger.error(f"Cline context validation failed: {project_path}")
        return False
    
    logger.info(f"Cline project validation successful: {project_path}")
    return True

def cline_critical_operation_wrapper(operation_name: str, target_dir: str, operation_func: Callable, *args, **kwargs) -> bool:
    """Cline-specific critical operation wrapper"""
    logger.info(f"Executing Cline critical operation: {operation_name}")
    
    target_path = Path(target_dir)
    
    # Cline-specific pre-operation checks
    if not _cline_pre_operation_checks(target_path, operation_name):
        logger.warning(f"Cline pre-operation checks failed for {operation_name}")
        # Continue anyway but log the issue
    
    try:
        # Execute the operation
        result = operation_func(*args, **kwargs)
        
        # Cline-specific post-operation validation
        if not _cline_post_operation_validation(target_path, operation_name):
            logger.error(f"Cline post-operation validation failed for {operation_name}")
            return False
        
        logger.info(f"Cline critical operation successful: {operation_name}")
        return True
        
    except Exception as e:
        logger.error(f"Cline critical operation failed: {operation_name} - {e}")
        logger.debug(f"Traceback: {traceback.format_exc()}")
        
        # Cline-specific error recovery
        return _cline_error_recovery(operation_name, target_dir, str(e))

def cline_pre_operation_hook(target_dir: str, operation_type: str) -> bool:
    """Cline-specific pre-operation hook"""
    logger.info(f"Cline pre-operation hook for {operation_type}")
    
    target_path = Path(target_dir)
    
    # Create checkpoint before critical operations
    if operation_type in ["file_write", "context_update", "memory_bank_update"]:
        if not _create_cline_checkpoint(target_path, operation_type):
            logger.warning("Failed to create checkpoint before operation")
    
    # Validate memory bank integrity
    if not _validate_memory_bank(target_path):
        logger.warning("Memory bank integrity check failed before operation")
    
    return True

def cline_post_operation_hook(target_dir: str, operation_type: str, success: bool) -> bool:
    """Cline-specific post-operation hook"""
    logger.info(f"Cline post-operation hook for {operation_type}, success: {success}")
    
    target_path = Path(target_dir)
    
    if success:
        # Validate context consistency after successful operations
        if not _validate_cline_context(target_path):
            logger.error("Cline context validation failed after operation")
            return False
        
        # Update context currency
        if operation_type in ["context_update", "memory_bank_update"]:
            _update_context_currency(target_path)
    
    return True

def cline_error_recovery_hook(operation_name: str, target_dir: str, error_details: str) -> bool:
    """Cline-specific error recovery hook"""
    logger.info(f"Cline error recovery for {operation_name}")
    
    target_path = Path(target_dir)
    
    # Try to restore from latest checkpoint
    if _restore_from_checkpoint(target_path, operation_name):
        logger.info("Successfully restored from checkpoint")
        return True
    
    # Try memory bank repair
    if _repair_memory_bank(target_path):
        logger.info("Successfully repaired memory bank")
        return True
    
    logger.error("Cline error recovery failed")
    return False

def _validate_cline_structure(target_path: Path) -> bool:
    """Validate Cline project structure"""
    required_directories = [
        "memory_bank",
        "memory_bank/global_context",
        "memory_bank/project_context",
        "memory_bank/workflow_context",
        "memory_bank/technical_context",
        "memory_bank/active_context",
        "distributed_contexts"
    ]
    
    for directory in required_directories:
        if not (target_path / directory).exists():
            logger.error(f"Missing required directory: {directory}")
            return False
    
    required_files = [
        "AGENTS.md",
        "README.md",
        "memory_bank/README.md"
    ]
    
    for file in required_files:
        if not (target_path / file).exists():
            logger.error(f"Missing required file: {file}")
            return False
    
    return True

def _validate_cline_context(target_path: Path) -> bool:
    """Validate Cline-specific context files"""
    context_files = [
        "memory_bank/global_context/design_principles.md",
        "memory_bank/project_context/project_state.json",
        "memory_bank/workflow_context/bootstrap_instructions.md",
        "memory_bank/workflow_context/change_management.md"
    ]
    
    for context_file in context_files:
        file_path = target_path / context_file
        if not file_path.exists():
            logger.error(f"Missing context file: {context_file}")
            return False
        
        # Validate file content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content.strip():
                    logger.error(f"Empty context file: {context_file}")
                    return False
        except Exception as e:
            logger.error(f"Cannot read context file {context_file}: {e}")
            return False
    
    return True

def _validate_memory_bank(target_path: Path) -> bool:
    """Validate memory bank structure and integrity"""
    memory_bank_dir = target_path / "memory_bank"
    
    # Check for corruption in memory bank files
    for md_file in memory_bank_dir.rglob("*.md"):
        try:
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Check for basic markdown structure
                if not content.startswith('#') and not content.startswith('##'):
                    logger.warning(f"Memory bank file may have structure issues: {md_file}")
        except Exception as e:
            logger.error(f"Cannot read memory bank file {md_file}: {e}")
            return False
    
    # Validate JSON files in memory bank
    for json_file in memory_bank_dir.rglob("*.json"):
        try:
            with open(json_file, 'r') as f:
                json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in memory bank file {json_file}: {e}")
            return False
        except Exception as e:
            logger.error(f"Cannot read memory bank file {json_file}: {e}")
            return False
    
    return True

def _is_cline_project(project_path: Path) -> bool:
    """Check if a project is a Cline Decentralized Context project"""
    # Check for Cline-specific files and directories
    cline_indicators = [
        "memory_bank",
        "AGENTS.md",
        "distributed_contexts"
    ]
    
    for indicator in cline_indicators:
        if not (project_path / indicator).exists():
            return False
    
    return True

def _cline_pre_operation_checks(target_path: Path, operation_name: str) -> bool:
    """Cline-specific pre-operation checks"""
    # Check memory bank integrity before operations
    if not _validate_memory_bank(target_path):
        logger.warning("Memory bank integrity check failed before operation")
        return False
    
    # Check for pending changes conflicts
    pending_changes_dir = target_path / "distributed_contexts" / "pending_changes"
    if pending_changes_dir.exists():
        # Validate pending changes don't conflict with operation
        pass  # Implementation depends on operation type
    
    return True

def _cline_post_operation_validation(target_path: Path, operation_name: str) -> bool:
    """Cline-specific post-operation validation"""
    # Re-validate memory bank after operations
    if not _validate_memory_bank(target_path):
        logger.error("Memory bank integrity check failed after operation")
        return False
    
    # Validate context consistency
    if not _validate_cline_context(target_path):
        logger.error("Cline context validation failed after operation")
        return False
    
    return True

def _cline_error_recovery(operation_name: str, target_dir: str, error_details: str) -> bool:
    """Cline-specific error recovery"""
    logger.info(f"Attempting Cline-specific error recovery for {operation_name}")
    
    target_path = Path(target_dir)
    
    # Try to restore from latest checkpoint
    checkpoint_dir = target_path / ".cdrs" / "backups" / "checkpoints"
    if checkpoint_dir.exists():
        latest_checkpoint = max(checkpoint_dir.iterdir(), key=lambda p: p.stat().st_mtime, default=None)
        if latest_checkpoint:
            try:
                # Restore memory bank from checkpoint
                memory_bank_backup = latest_checkpoint / "memory_bank"
                if memory_bank_backup.exists():
                    memory_bank_dir = target_path / "memory_bank"
                    shutil.rmtree(memory_bank_dir)
                    shutil.copytree(memory_bank_backup, memory_bank_dir)
                    logger.info("Restored memory bank from checkpoint")
                    return True
            except Exception as e:
                logger.error(f"Checkpoint restoration failed: {e}")
    
    logger.error("Cline-specific error recovery failed")
    return False

def _create_cline_checkpoint(target_path: Path, operation_type: str) -> bool:
    """Create Cline-specific checkpoint"""
    try:
        checkpoint_dir = target_path / ".cdrs" / "backups" / "checkpoints"
        checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = int(time.time())
        checkpoint_name = f"checkpoint_{operation_type}_{timestamp}"
        checkpoint_path = checkpoint_dir / checkpoint_name
        
        # Create checkpoint metadata
        metadata = {
            "timestamp": timestamp,
            "operation_type": operation_type,
            "memory_bank_snapshot": True,
            "distributed_contexts_snapshot": True,
            "config_snapshot": True
        }
        
        # Backup memory bank
        memory_bank_dir = target_path / "memory_bank"
        if memory_bank_dir.exists():
            shutil.copytree(memory_bank_dir, checkpoint_path / "memory_bank", dirs_exist_ok=True)
        
        # Backup distributed contexts
        distributed_contexts_dir = target_path / "distributed_contexts"
        if distributed_contexts_dir.exists():
            shutil.copytree(distributed_contexts_dir, checkpoint_path / "distributed_contexts", dirs_exist_ok=True)
        
        # Backup CDRS config
        cdrs_config = target_path / ".cdrs" / "config.yaml"
        if cdrs_config.exists():
            shutil.copy2(cdrs_config, checkpoint_path / "config.yaml")
        
        # Save metadata
        with open(checkpoint_path / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Created checkpoint: {checkpoint_name}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to create checkpoint: {e}")
        return False

def _restore_from_checkpoint(target_path: Path, operation_name: str) -> bool:
    """Restore from latest checkpoint"""
    try:
        checkpoint_dir = target_path / ".cdrs" / "backups" / "checkpoints"
        if not checkpoint_dir.exists():
            logger.warning("No checkpoints available for restoration")
            return False
        
        latest_checkpoint = max(checkpoint_dir.iterdir(), key=lambda p: p.stat().st_mtime, default=None)
        if not latest_checkpoint:
            logger.warning("No checkpoints found for restoration")
            return False
        
        logger.info(f"Restoring from checkpoint: {latest_checkpoint.name}")
        
        # Restore memory bank
        memory_bank_backup = latest_checkpoint / "memory_bank"
        if memory_bank_backup.exists():
            memory_bank_dir = target_path / "memory_bank"
            shutil.rmtree(memory_bank_dir)
            shutil.copytree(memory_bank_backup, memory_bank_dir)
            logger.info("Restored memory bank from checkpoint")
        
        # Restore distributed contexts
        distributed_contexts_backup = latest_checkpoint / "distributed_contexts"
        if distributed_contexts_backup.exists():
            distributed_contexts_dir = target_path / "distributed_contexts"
            shutil.rmtree(distributed_contexts_dir)
            shutil.copytree(distributed_contexts_backup, distributed_contexts_dir)
            logger.info("Restored distributed contexts from checkpoint")
        
        return True
        
    except Exception as e:
        logger.error(f"Checkpoint restoration failed: {e}")
        return False

def _repair_memory_bank(target_path: Path) -> bool:
    """Repair memory bank structure and content"""
    try:
        memory_bank_dir = target_path / "memory_bank"
        
        # Check for missing required directories
        required_dirs = [
            "global_context",
            "project_context", 
            "workflow_context",
            "technical_context",
            "active_context"
        ]
        
        for required_dir in required_dirs:
            dir_path = memory_bank_dir / required_dir
            if not dir_path.exists():
                logger.info(f"Creating missing directory: {required_dir}")
                dir_path.mkdir(parents=True, exist_ok=True)
        
        # Repair corrupted JSON files
        for json_file in memory_bank_dir.rglob("*.json"):
            try:
                with open(json_file, 'r') as f:
                    data = json.load(f)
                
                # Re-write to fix any formatting issues
                with open(json_file, 'w') as f:
                    json.dump(data, f, indent=2)
                    
            except json.JSONDecodeError:
                logger.warning(f"Cannot repair corrupted JSON file: {json_file}")
                # Skip this file, don't fail the entire repair
        
        # Fix basic markdown structure issues
        for md_file in memory_bank_dir.rglob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Basic structure fix - ensure file starts with heading
                if content and not content.startswith('#'):
                    content = f"# {md_file.stem}\n\n{content}"
                    with open(md_file, 'w', encoding='utf-8') as f:
                        f.write(content)
                        
            except Exception as e:
                logger.warning(f"Cannot repair markdown file {md_file}: {e}")
        
        logger.info("Memory bank repair completed")
        return True
        
    except Exception as e:
        logger.error(f"Memory bank repair failed: {e}")
        return False

def _update_context_currency(target_path: Path) -> bool:
    """Update context currency information"""
    try:
        project_state_file = target_path / "memory_bank" / "project_context" / "project_state.json"
        
        if project_state_file.exists():
            with open(project_state_file, 'r') as f:
                project_state = json.load(f)
            
            # Update last modified timestamp
            project_state['last_updated'] = time.time()
            project_state['currency'] = 'current'
            
            with open(project_state_file, 'w') as f:
                json.dump(project_state, f, indent=2)
            
            logger.info("Updated context currency information")
            return True
        
        return False
        
    except Exception as e:
        logger.error(f"Failed to update context currency: {e}")
        return False

# Integration with CDRS core
def get_cline_integration_config() -> Dict[str, Any]:
    """Get Cline-specific integration configuration"""
    return {
        "hooks": {
            "bootstrap": cline_bootstrap_integration,
            "project_discovery": cline_project_discovery_integration,
            "critical_operation": cline_critical_operation_wrapper,
            "pre_operation": cline_pre_operation_hook,
            "post_operation": cline_post_operation_hook,
            "error_recovery": cline_error_recovery_hook
        },
        "validation": {
            "structure": _validate_cline_structure,
            "context": _validate_cline_context,
            "memory_bank": _validate_memory_bank,
            "project_type": _is_cline_project
        },
        "recovery": {
            "checkpoint": _create_cline_checkpoint,
            "restore": _restore_from_checkpoint,
            "repair": _repair_memory_bank
        }
    }