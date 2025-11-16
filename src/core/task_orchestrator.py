"""
Task orchestrator
Coordinates task distribution and execution

Note: This class provides a higher-level abstraction for task orchestration.
It's currently not used in the main workflow but is available for future
extensions or custom implementations that need more control over task coordination.
"""

import time
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class TaskOrchestrator:
    """
    Orchestrates task distribution and execution across nodes
    
    This class provides a wrapper around TaskManager for applications that
    need more structured task coordination. It maintains state about the
    current task and provides convenience methods.
    
    Example usage:
        orchestrator = TaskOrchestrator(task_manager, "worker-01")
        task = orchestrator.get_next_task()
        if task:
            # Process task
            orchestrator.update_task_progress(task['id'], 50)
            orchestrator.mark_task_completed(task['id'])
    """
    
    def __init__(self, task_repository, node_name: str):
        """
        Initialize task orchestrator
        
        Args:
            task_repository: Task repository instance (TaskManager)
            node_name: Name of the current node
        """
        self.task_repository = task_repository
        self.node_name = node_name
        self.current_task = None
    
    def get_next_task(self) -> Optional[Dict[str, Any]]:
        """
        Get next available task for this node
        
        Returns:
            Task dictionary or None if no tasks available
        """
        try:
            task = self.task_repository.get_next_task(self.node_name)
            if task:
                self.current_task = task
                logger.info(f"Task {task['id']} assigned to node {self.node_name}")
            return task
        except Exception as e:
            logger.error(f"Error getting next task: {e}")
            return None
    
    def release_task(self, task_id: int) -> bool:
        """
        Release a task (mark as not running)
        
        Args:
            task_id: ID of task to release
            
        Returns:
            True if successful, False otherwise
        """
        try:
            success = self.task_repository.release_task(task_id)
            if success:
                logger.info(f"Task {task_id} released")
                if self.current_task and self.current_task['id'] == task_id:
                    self.current_task = None
            return success
        except Exception as e:
            logger.error(f"Error releasing task {task_id}: {e}")
            return False
    
    def mark_task_completed(self, task_id: int) -> bool:
        """
        Mark a task as completed
        
        Args:
            task_id: ID of task to mark as completed
            
        Returns:
            True if successful, False otherwise
        """
        try:
            success = self.task_repository.mark_task_completed(task_id)
            if success:
                logger.info(f"Task {task_id} marked as completed")
                if self.current_task and self.current_task['id'] == task_id:
                    self.current_task = None
            return success
        except Exception as e:
            logger.error(f"Error marking task {task_id} as completed: {e}")
            return False
    
    def update_task_progress(self, task_id: int, progress: int) -> bool:
        """
        Update task progress
        
        Args:
            task_id: ID of task
            progress: New progress value
            
        Returns:
            True if successful, False otherwise
        """
        try:
            success = self.task_repository.update_task_progress(task_id, progress)
            if success:
                logger.debug(f"Task {task_id} progress updated to {progress}")
            return success
        except Exception as e:
            logger.error(f"Error updating task {task_id} progress: {e}")
            return False
