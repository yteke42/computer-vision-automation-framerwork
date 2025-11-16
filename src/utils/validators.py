"""
Input validation utilities
Validates inputs and data integrity
"""

import logging
from typing import Optional, Any, Callable, Tuple

logger = logging.getLogger(__name__)

def validate_progress(progress: Optional[int], current_progress: int = 0, max_progress: int = 100) -> Tuple[bool, Optional[int]]:
    """
    Validate progress value
    
    Args:
        progress: Progress value to validate
        current_progress: Current progress value (for comparison)
        max_progress: Maximum allowed progress value
        
    Returns:
        Tuple of (is_valid, corrected_progress)
    """
    if progress is None:
        logger.warning("Progress validation failed: value is None")
        return False, None
    
    if not isinstance(progress, int):
        logger.warning(f"Progress validation failed: value is not an integer ({type(progress)})")
        return False, None
    
    if progress < 0:
        logger.warning(f"Progress validation failed: value is negative ({progress})")
        return False, None
    
    if progress > max_progress:
        logger.warning(f"Progress {progress} exceeds maximum {max_progress}. Capping at {max_progress}.")
        return True, max_progress
    
    if progress < current_progress:
        logger.warning(
            f"Progress {progress} is less than current progress {current_progress}. "
            "Skipping update."
        )
        return False, None
    
    if progress == current_progress:
        logger.debug(f"Progress unchanged ({progress}). Skipping update.")
        return False, None
    
    return True, progress

def validate_task_id(task_id: Optional[int]) -> bool:
    """
    Validate task ID
    
    Args:
        task_id: Task ID to validate
        
    Returns:
        True if valid, False otherwise
    """
    if task_id is None:
        logger.warning("Task ID validation failed: value is None")
        return False
    
    if not isinstance(task_id, int):
        logger.warning(f"Task ID validation failed: value is not an integer ({type(task_id)})")
        return False
    
    if task_id <= 0:
        logger.warning(f"Task ID validation failed: value is not positive ({task_id})")
        return False
    
    return True

def validate_credentials(credentials: Optional[str]) -> bool:
    """
    Validate credentials string
    
    Args:
        credentials: Credentials string to validate
        
    Returns:
        True if valid, False otherwise
    """
    if credentials is None:
        logger.warning("Credentials validation failed: value is None")
        return False
    
    if not isinstance(credentials, str):
        logger.warning(f"Credentials validation failed: value is not a string ({type(credentials)})")
        return False
    
    if len(credentials.strip()) == 0:
        logger.warning("Credentials validation failed: value is empty")
        return False
    
    return True

def validate_node_name(node_name: Optional[str]) -> bool:
    """
    Validate node name
    
    Args:
        node_name: Node name to validate
        
    Returns:
        True if valid, False otherwise
    """
    if node_name is None:
        logger.warning("Node name validation failed: value is None")
        return False
    
    if not isinstance(node_name, str):
        logger.warning(f"Node name validation failed: value is not a string ({type(node_name)})")
        return False
    
    if len(node_name.strip()) == 0:
        logger.warning("Node name validation failed: value is empty")
        return False
    
    return True

def validate_range(value: Any, min_val: float, max_val: float, inclusive: bool = True) -> bool:
    """
    Validate that a value is within a range
    
    Args:
        value: Value to validate
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        inclusive: Whether range is inclusive
        
    Returns:
        True if valid, False otherwise
    """
    try:
        num_value = float(value)
    except (ValueError, TypeError):
        logger.warning(f"Range validation failed: value '{value}' is not a number")
        return False
    
    if inclusive:
        if num_value < min_val or num_value > max_val:
            logger.warning(f"Range validation failed: {num_value} not in [{min_val}, {max_val}]")
            return False
    else:
        if num_value <= min_val or num_value >= max_val:
            logger.warning(f"Range validation failed: {num_value} not in ({min_val}, {max_val})")
            return False
    
    return True

def validate_not_none(value: Any, name: str = "value") -> bool:
    """
    Validate that a value is not None
    
    Args:
        value: Value to validate
        name: Name of the value for error messages
        
    Returns:
        True if valid, False otherwise
    """
    if value is None:
        logger.warning(f"{name} validation failed: value is None")
        return False
    return True

def validate_not_empty(value: Any, name: str = "value") -> bool:
    """
    Validate that a value is not empty
    
    Args:
        value: Value to validate
        name: Name of the value for error messages
        
    Returns:
        True if valid, False otherwise
    """
    if value is None:
        logger.warning(f"{name} validation failed: value is None")
        return False
    
    if isinstance(value, str) and len(value.strip()) == 0:
        logger.warning(f"{name} validation failed: value is empty string")
        return False
    
    if isinstance(value, (list, dict, tuple, set)) and len(value) == 0:
        logger.warning(f"{name} validation failed: value is empty collection")
        return False
    
    return True

def validate_with_custom(func: Callable[[Any], bool], value: Any, name: str = "value") -> bool:
    """
    Validate a value using a custom validation function
    
    Args:
        func: Custom validation function that returns True if valid
        value: Value to validate
        name: Name of the value for error messages
        
    Returns:
        True if valid, False otherwise
    """
    try:
        if not func(value):
            logger.warning(f"{name} validation failed: custom validation function returned False")
            return False
        return True
    except Exception as e:
        logger.error(f"{name} validation error: {e}")
        return False
