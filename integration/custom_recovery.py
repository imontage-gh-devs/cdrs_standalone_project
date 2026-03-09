#!/usr/bin/env python3
"""
Cline-specific custom recovery strategies
This file contains custom recovery logic specific to Cline Decentralized Context
"""

import logging
import json
import shutil
import time
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable

logger = logging.getLogger("CDRS")

def restore_cline_context(target_path: Path, issues: List[str]) -> bool:
    """Restore Cline-specific context files from corruption"""
    logger.info("Attempting to restore Cline context files")
    
    try:
        # Create backup of current state
        backup_dir = target_path / ".cdrs" / "backups" / "context_backup"
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup current corrupted files
        memory_bank_dir = target_path / "memory_bank"
        if memory_bank_dir.exists():
            shutil.copytree(memory_bank_dir, backup_dir / "memory_bank", dirs_exist_ok=True)
        
        # Restore from latest checkpoint
        checkpoint_dir = target_path / ".cdrs" / "backups" / "checkpoints"
        if checkpoint_dir.exists():
            latest_checkpoint = max(checkpoint_dir.iterdir(), key=lambda p: p.stat().st_mtime, default=None)
            if latest_checkpoint:
                memory_bank_backup = latest_checkpoint / "memory_bank"
                if memory_bank_backup.exists():
                    shutil.rmtree(memory_bank_dir)
                    shutil.copytree(memory_bank_backup, memory_bank_dir)
                    logger.info("Restored memory bank from checkpoint")
                    return True
        
        # If no checkpoint available, try to repair individual files
        if not _repair_context_files(memory_bank_dir):
            logger.error("Failed to restore context files")
            return False
        
        logger.info("Successfully restored Cline context files")
        return True
        
    except Exception as e:
        logger.error(f"Context restoration failed: {e}")
        return False

def repair_memory_bank(target_path: Path, issues: List[str]) -> bool:
    """Repair memory bank structure and content"""
    logger.info("Attempting to repair memory bank")
    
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
        json_repaired = False
        for json_file in memory_bank_dir.rglob("*.json"):
            try:
                with open(json_file, 'r') as f:
                    data = json.load(f)
                
                # Re-write to fix any formatting issues
                with open(json_file, 'w') as f:
                    json.dump(data, f, indent=2)
                
                json_repaired = True
                
            except json.JSONDecodeError:
                logger.warning(f"Cannot repair corrupted JSON file: {json_file}")
                # Try to restore from backup if available
                backup_file = json_file.with_suffix('.json.backup')
                if backup_file.exists():
                    shutil.copy2(backup_file, json_file)
                    logger.info(f"Restored {json_file} from backup")
                    json_repaired = True
        
        # Fix basic markdown structure issues
        md_repaired = False
        for md_file in memory_bank_dir.rglob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Basic structure fix - ensure file starts with heading
                if content and not content.startswith('#'):
                    content = f"# {md_file.stem}\n\n{content}"
                    with open(md_file, 'w', encoding='utf-8') as f:
                        f.write(content)
                    md_repaired = True
                        
            except Exception as e:
                logger.warning(f"Cannot repair markdown file {md_file}: {e}")
        
        # Update project state currency
        project_state_file = memory_bank_dir / "project_context" / "project_state.json"
        if project_state_file.exists():
            try:
                with open(project_state_file, 'r') as f:
                    project_state = json.load(f)
                
                # Update currency information
                project_state['last_updated'] = time.time()
                project_state['currency'] = 'current'
                
                with open(project_state_file, 'w') as f:
                    json.dump(project_state, f, indent=2)
                
                logger.info("Updated project state currency")
                
            except Exception as e:
                logger.warning(f"Cannot update project state: {e}")
        
        if json_repaired or md_repaired:
            logger.info("Successfully repaired memory bank")
            return True
        else:
            logger.info("No memory bank repairs needed")
            return True
        
    except Exception as e:
        logger.error(f"Memory bank repair failed: {e}")
        return False

def recover_distributed_contexts(target_path: Path, issues: List[str]) -> bool:
    """Recover distributed contexts from corruption"""
    logger.info("Attempting to recover distributed contexts")
    
    try:
        distributed_contexts_dir = target_path / "distributed_contexts"
        
        # Check for missing distributed contexts directory
        if not distributed_contexts_dir.exists():
            logger.info("Creating missing distributed_contexts directory")
            distributed_contexts_dir.mkdir(parents=True, exist_ok=True)
        
        # Recover pending changes
        pending_changes_dir = distributed_contexts_dir / "pending_changes"
        if pending_changes_dir.exists():
            # Validate and repair pending changes files
            for pending_file in pending_changes_dir.glob("*.json"):
                try:
                    with open(pending_file, 'r') as f:
                        data = json.load(f)
                    
                    # Validate required fields
                    required_fields = ['change_id', 'timestamp', 'operation', 'target_file', 'description']
                    missing_fields = [field for field in required_fields if field not in data]
                    
                    if missing_fields:
                        logger.warning(f"Missing fields in {pending_file}: {missing_fields}")
                        # Remove invalid pending change file
                        pending_file.unlink()
                        logger.info(f"Removed invalid pending change file: {pending_file}")
                    
                except json.JSONDecodeError:
                    logger.warning(f"Invalid JSON in pending changes file: {pending_file}")
                    # Remove corrupted file
                    pending_file.unlink()
                    logger.info(f"Removed corrupted pending change file: {pending_file}")
        
        # Recover distributed context files
        for context_file in distributed_contexts_dir.rglob("*.json"):
            try:
                with open(context_file, 'r') as f:
                    data = json.load(f)
                
                # Validate context structure
                if 'context_type' not in data:
                    logger.warning(f"Missing context_type in {context_file}")
                    data['context_type'] = 'unknown'
                
                if 'last_modified' not in data:
                    data['last_modified'] = time.time()
                
                # Re-write to fix formatting
                with open(context_file, 'w') as f:
                    json.dump(data, f, indent=2)
                    
            except json.JSONDecodeError:
                logger.warning(f"Cannot repair distributed context file: {context_file}")
                # Try to restore from backup
                backup_file = context_file.with_suffix('.json.backup')
                if backup_file.exists():
                    shutil.copy2(backup_file, context_file)
                    logger.info(f"Restored {context_file} from backup")
        
        logger.info("Successfully recovered distributed contexts")
        return True
        
    except Exception as e:
        logger.error(f"Distributed contexts recovery failed: {e}")
        return False

def repair_cross_references(target_path: Path, issues: List[str]) -> bool:
    """Repair broken cross-references in context files"""
    logger.info("Attempting to repair cross-references")
    
    try:
        repaired_count = 0
        
        # Fix broken cross-references in markdown files
        for md_file in target_path.rglob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Find and fix broken links
                import re
                links = re.findall(r'\[.*?\]\((.*?)\)', content)
                
                for link in links:
                    if link.startswith('../') or link.startswith('./'):
                        target_path_link = md_file.parent / link
                        if not target_path_link.exists():
                            # Try to find the correct path
                            corrected_link = _find_correct_link_path(target_path, link)
                            if corrected_link:
                                content = content.replace(f"]({link})", f"]({corrected_link})")
                                repaired_count += 1
                                logger.info(f"Fixed broken link in {md_file}: {link} -> {corrected_link}")
                
                # Write back if changes were made
                if repaired_count > 0:
                    with open(md_file, 'w', encoding='utf-8') as f:
                        f.write(content)
                
            except Exception as e:
                logger.warning(f"Cannot process file {md_file}: {e}")
        
        if repaired_count > 0:
            logger.info(f"Successfully repaired {repaired_count} cross-references")
            return True
        else:
            logger.info("No cross-references needed repair")
            return True
        
    except Exception as e:
        logger.error(f"Cross-reference repair failed: {e}")
        return False

def restore_from_backup(target_path: Path, issues: List[str]) -> bool:
    """Restore from backup files"""
    logger.info("Attempting to restore from backup files")
    
    try:
        restored_count = 0
        
        # Look for backup files and restore them
        for backup_file in target_path.rglob("*.backup"):
            original_file = backup_file.with_suffix('')
            
            if original_file.exists():
                # Check if original is corrupted
                if _is_file_corrupted(original_file):
                    logger.info(f"Restoring {original_file} from {backup_file}")
                    shutil.copy2(backup_file, original_file)
                    restored_count += 1
            else:
                # Original file doesn't exist, restore it
                logger.info(f"Restoring missing {original_file} from {backup_file}")
                shutil.copy2(backup_file, original_file)
                restored_count += 1
        
        if restored_count > 0:
            logger.info(f"Successfully restored {restored_count} files from backup")
            return True
        else:
            logger.info("No files needed restoration from backup")
            return True
        
    except Exception as e:
        logger.error(f"Backup restoration failed: {e}")
        return False

def _repair_context_files(memory_bank_dir: Path) -> bool:
    """Repair individual context files"""
    try:
        repaired = False
        
        # Repair design principles
        design_file = memory_bank_dir / "global_context" / "design_principles.md"
        if design_file.exists():
            with open(design_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.startswith('# Design Principles'):
                content = "# Design Principles\n\n" + content
                with open(design_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                repaired = True
        
        # Repair bootstrap instructions
        bootstrap_file = memory_bank_dir / "workflow_context" / "bootstrap_instructions.md"
        if bootstrap_file.exists():
            with open(bootstrap_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.startswith('# Bootstrap Instructions'):
                content = "# Bootstrap Instructions\n\n" + content
                with open(bootstrap_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                repaired = True
        
        # Repair change management
        change_file = memory_bank_dir / "workflow_context" / "change_management.md"
        if change_file.exists():
            with open(change_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.startswith('# Change Management'):
                content = "# Change Management\n\n" + content
                with open(change_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                repaired = True
        
        return repaired
        
    except Exception as e:
        logger.error(f"Context file repair failed: {e}")
        return False

def _find_correct_link_path(target_path: Path, broken_link: str) -> Optional[str]:
    """Find the correct path for a broken link"""
    try:
        # Try different variations to find the correct path
        link_parts = broken_link.split('/')
        
        # Try to find the file in different locations
        for root_dir in ['memory_bank', 'distributed_contexts']:
            potential_path = target_path / root_dir / '/'.join(link_parts)
            if potential_path.exists():
                # Calculate relative path from current file location
                return str(potential_path.relative_to(target_path))
        
        # Try searching in all directories
        for file_path in target_path.rglob(link_parts[-1]):
            if file_path.exists():
                return str(file_path.relative_to(target_path))
        
        return None
        
    except Exception as e:
        logger.error(f"Failed to find correct link path: {e}")
        return None

def _is_file_corrupted(file_path: Path) -> bool:
    """Check if a file is corrupted"""
    try:
        if file_path.suffix == '.json':
            with open(file_path, 'r') as f:
                json.load(f)
        elif file_path.suffix == '.md':
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content.strip():
                    return True
        
        return False
        
    except Exception:
        return True

# Registry of custom recovery functions
CUSTOM_RECOVERY_STRATEGIES = {
    "cline_context_restoration": restore_cline_context,
    "memory_bank_repair": repair_memory_bank,
    "distributed_contexts_recovery": recover_distributed_contexts,
    "cross_reference_repair": repair_cross_references,
    "backup_restoration": restore_from_backup
}

def get_custom_recovery_strategies() -> Dict[str, callable]:
    """Get all custom recovery strategies"""
    return CUSTOM_RECOVERY_STRATEGIES

def run_custom_recovery(strategy_name: str, target_path: Path, issues: List[str]) -> bool:
    """Run a specific custom recovery strategy"""
    if strategy_name not in CUSTOM_RECOVERY_STRATEGIES:
        logger.error(f"Unknown recovery strategy: {strategy_name}")
        return False
    
    try:
        recovery_func = CUSTOM_RECOVERY_STRATEGIES[strategy_name]
        return recovery_func(target_path, issues)
    except Exception as e:
        logger.error(f"Recovery strategy {strategy_name} failed: {e}")
        return False