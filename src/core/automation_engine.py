"""
Main automation engine
Orchestrates task execution and manages workflow
"""

import sys
import os
import time
import logging
import socket
from typing import Optional, Dict, Any

# Add the parent directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our database modules
from src.database import task_repository, connection_pool

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('automation.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def get_node_name():
    """Get the computer/node name for tracking"""
    return socket.gethostname()

def run_session_initialization(task_credentials: str) -> bool:
    """Initialize application session for a task"""
    try:
        logger.info(f"Initializing session for task")
        from src.automation import session_manager
        session_manager.initialize_session(task_credentials)
        logger.info(f"Successfully initialized session")
        return True
    except Exception as e:
        logger.error(f"Session initialization failed: {e}")
        return False

def run_task_execution(task_id: int, current_progress: int) -> bool:
    """Run the task execution script"""
    logger.info(f"Starting task execution for task {task_id} (Progress: {current_progress})")
    
    try:
        import subprocess
        # In a real implementation, this would be a Python module or executable
        # For now, we'll use a placeholder path
        script_path = os.path.join("src", "core", "state_machine.py")
        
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
            process = subprocess.Popen([sys.executable, script_path],
                                     stdout=None,  # Use parent's stdout
                                     stderr=None,  # Use parent's stderr
                                     text=True,
                                     env=env)
            
            start_time = time.time()
            
            while process.poll() is None:
                if time.time() - start_time > 30:
                    try:
                        conn = task_repository.task_manager.db_manager.get_connection()
                        with conn.cursor() as cur:
                            cur.execute("SELECT progress FROM tasks WHERE id = %s", (task_id,))
                            result = cur.fetchone()
                            if result:
                                db_progress = result[0]
                                if db_progress > current_progress:
                                    logger.info(f"Progress updated from {current_progress} to {db_progress}")
                                    current_progress = db_progress
                                    if db_progress >= 100:  # Assuming 100 is completion
                                        logger.info(f"Task reached completion! Stopping automation.")
                                        process.terminate()
                                        return True
                        task_repository.task_manager.db_manager.return_connection(conn)
                        start_time = time.time()
                    except Exception as e:
                        logger.error(f"Error checking progress: {e}")
                
                time.sleep(5)
            
            # Wait for process to complete
            process.wait()
            
            try:
                conn = task_repository.task_manager.db_manager.get_connection()
                with conn.cursor() as cur:
                    cur.execute("SELECT progress FROM tasks WHERE id = %s", (task_id,))
                    result = cur.fetchone()
                    if result:
                        final_progress = result[0]
                        logger.info(f"Process ended. Current progress: {final_progress}")
                        if final_progress >= 100:
                            logger.info(f"Task reached completion! Automation complete.")
                            return True
                        elif final_progress > current_progress:
                            logger.info(f"Progress increased from {current_progress} to {final_progress}. Continuing...")
                            current_progress = final_progress
                        else:
                            logger.info(f"No progress increase. Restarting automation...")
                task_repository.task_manager.db_manager.return_connection(conn)
            except Exception as e:
                logger.error(f"Error checking final progress: {e}")
            
            time.sleep(5)
        
        logger.error(f"Reached maximum attempts ({max_attempts}). Stopping automation.")
        return False
        
    except Exception as e:
        logger.error(f"Error running task execution: {e}")
        return False

def mark_task_completed(task_id: int) -> bool:
    """Mark a task as completed"""
    try:
        conn = task_repository.task_manager.db_manager.get_connection()
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE tasks
                SET is_running = FALSE, node_name = NULL
                WHERE id = %s
            """, (task_id,))
            conn.commit()
            logger.info(f"Task {task_id} marked as completed")
            return True
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f"Error marking task completed: {e}")
        return False
    finally:
        if conn:
            task_repository.task_manager.db_manager.return_connection(conn)

def main_automation_loop():
    """Main automation loop"""
    node_name = get_node_name()
    logger.info(f"Starting automation on node: {node_name}")
    
    while True:
        try:
            # Get next available task
            task = task_repository.task_manager.get_next_task(node_name)
            
            if not task:
                logger.info("No available tasks. Waiting 60 seconds...")
                time.sleep(60)
                continue
            
            logger.info(f"Processing task {task['id']}: {task['name']} (Progress: {task['progress']})")
            
            # Initialize session for the task
            if not run_session_initialization(task.get('credentials', '')):
                logger.error(f"Failed to initialize session for task {task['id']}")
                task_repository.task_manager.release_task(task['id'])
                continue
            
            # Run the task execution until completion
            success = run_task_execution(task['id'], task['progress'])
            
            if success:
                logger.info(f"Task {task['id']} completed successfully!")
                mark_task_completed(task['id'])
            else:
                logger.error(f"Task {task['id']} failed to complete")
                task_repository.task_manager.release_task(task['id'])
            
            # Small delay before next task
            time.sleep(5)
            
        except KeyboardInterrupt:
            logger.info("Automation stopped by user")
            break
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}")
            time.sleep(30)

if __name__ == "__main__":
    main_automation_loop()
