"""
Task executor
Executes tasks and monitors progress
"""

import os
import sys
import time
import subprocess
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

def execute_session_initialization(task_credentials: str) -> bool:
    """
    Execute session initialization for a task
    
    Args:
        task_credentials: Credentials needed for session initialization
        
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info(f"Initializing session for task")
        from ..automation import session_manager
        session_manager.initialize_session(task_credentials)
        logger.info(f"Successfully initialized session")
        return True
    except Exception as e:
        logger.error(f"Session initialization failed: {e}")
        return False

def execute_task_workflow(task_id: int, current_progress: int, 
                         script_path: Optional[str] = None) -> bool:
    """
    Execute task workflow script and monitor progress
    
    Args:
        task_id: ID of the task to execute
        current_progress: Current progress value (0-100)
        script_path: Optional path to execution script. If None, uses default state machine
        
    Returns:
        True if task completed (progress >= 100), False otherwise
    """
    logger.info(f"Starting task workflow for task {task_id} (Progress: {current_progress})")
    
    try:
        # Default to state machine script if not provided
        if script_path is None:
            script_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), 
                'core', 
                'state_machine.py'
            )
        
        if not os.path.exists(script_path):
            logger.error(f"Task execution script not found: {script_path}")
            return False
        
        max_attempts = 100
        attempt = 0
        
        while attempt < max_attempts:
            attempt += 1
            logger.info(f"Starting task execution (attempt {attempt})")
            
            # Set environment variable for task ID
            env = os.environ.copy()
            env['TASK_ID'] = str(task_id)
            
            # Start process without capturing output to see logs in real-time
            process = subprocess.Popen(
                [sys.executable, script_path],
                stdout=None,  # Use parent's stdout
                stderr=None,  # Use parent's stderr
                text=True,
                env=env
            )
            
            start_time = time.time()
            
            # Monitor process and check progress
            while process.poll() is None:
                if time.time() - start_time > 30:
                    try:
                        from ..database import task_manager
                        conn = task_manager.db_manager.get_connection()
                        with conn.cursor() as cur:
                            cur.execute("SELECT progress FROM tasks WHERE id = %s", (task_id,))
                            result = cur.fetchone()
                            if result:
                                db_progress = result[0]
                                if db_progress > current_progress:
                                    logger.info(f"Progress updated from {current_progress} to {db_progress}")
                                    current_progress = db_progress
                                    if db_progress >= 100:
                                        logger.info(f"Task reached completion! Stopping execution.")
                                        process.terminate()
                                        return True
                        task_manager.db_manager.return_connection(conn)
                        start_time = time.time()
                    except Exception as e:
                        logger.error(f"Error checking progress: {e}")
                
                time.sleep(5)
            
            # Wait for process to complete
            process.wait()
            
            # Check final progress
            try:
                from ..database import task_manager
                conn = task_manager.db_manager.get_connection()
                with conn.cursor() as cur:
                    cur.execute("SELECT progress FROM tasks WHERE id = %s", (task_id,))
                    result = cur.fetchone()
                    if result:
                        final_progress = result[0]
                        logger.info(f"Process ended. Current progress: {final_progress}")
                        if final_progress >= 100:
                            logger.info(f"Task reached completion! Execution complete.")
                            return True
                        elif final_progress > current_progress:
                            logger.info(f"Progress increased from {current_progress} to {final_progress}. Continuing...")
                            current_progress = final_progress
                        else:
                            logger.info(f"No progress increase. Restarting execution...")
                task_manager.db_manager.return_connection(conn)
            except Exception as e:
                logger.error(f"Error checking final progress: {e}")
            
            time.sleep(5)
        
        logger.error(f"Reached maximum attempts ({max_attempts}). Stopping execution.")
        return False
        
    except Exception as e:
        logger.error(f"Error running task execution: {e}")
        return False

def execute_task_with_monitoring(task_id: int, 
                                 current_progress: int,
                                 monitor_interval: int = 30) -> bool:
    """
    Execute task with progress monitoring
    
    Args:
        task_id: ID of the task
        current_progress: Current progress value
        monitor_interval: Interval in seconds to check progress
        
    Returns:
        True if task completed, False otherwise
    """
    return execute_task_workflow(task_id, current_progress)
