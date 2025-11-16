"""
Basic automation example
Simple example of using the automation framework to process tasks
"""

import sys
import os
import time
import logging

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import task_repository
from src.core.automation_engine import main_automation_loop
from src.utils.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

def example_add_task():
    """Example: Add a new task to the database"""
    logger.info("Example: Adding a new task")
    
    # Initialize database
    db_manager, task_manager = task_repository.initialize()
    
    # Add a task
    success, message = task_manager.add_task(
        name="Example-Task-001",
        credentials="username:password",
        notes="This is an example task for demonstration"
    )
    
    if success:
        logger.info(f"✓ {message}")
    else:
        logger.error(f"✗ {message}")
    
    return success

def example_get_tasks():
    """Example: Get all tasks from database"""
    logger.info("Example: Retrieving all tasks")
    
    # Initialize database
    db_manager, task_manager = task_repository.initialize()
    
    # Get all tasks
    tasks = task_manager.get_all_tasks()
    
    logger.info(f"Found {len(tasks)} tasks:")
    for task in tasks:
        logger.info(f"  - Task {task['id']}: {task['name']} (Progress: {task['progress']}%)")
    
    return tasks

def example_update_progress():
    """Example: Update task progress"""
    logger.info("Example: Updating task progress")
    
    # Initialize database
    db_manager, task_manager = task_repository.initialize()
    
    # Get first task
    tasks = task_manager.get_all_tasks()
    if not tasks:
        logger.warning("No tasks found. Add a task first.")
        return
    
    task = tasks[0]
    task_id = task['id']
    current_progress = task['progress']
    
    # Update progress
    new_progress = min(current_progress + 10, 100)
    success = task_manager.update_task_progress(task_id, new_progress)
    
    if success:
        logger.info(f"✓ Updated task {task_id} progress from {current_progress}% to {new_progress}%")
    else:
        logger.error(f"✗ Failed to update progress")
    
    return success

def example_run_automation():
    """Example: Run the main automation loop"""
    logger.info("Example: Running automation loop")
    logger.info("This will continuously process tasks from the database")
    logger.info("Press Ctrl+C to stop")
    
    try:
        # Run the main automation loop
        main_automation_loop()
    except KeyboardInterrupt:
        logger.info("Automation stopped by user")

if __name__ == "__main__":
    print("=" * 60)
    print("Basic Automation Examples")
    print("=" * 60)
    print()
    
    # Example 1: Add a task
    print("1. Adding a task...")
    example_add_task()
    print()
    
    # Example 2: Get tasks
    print("2. Retrieving tasks...")
    example_get_tasks()
    print()
    
    # Example 3: Update progress
    print("3. Updating task progress...")
    example_update_progress()
    print()
    
    # Example 4: Run automation (commented out by default)
    # Uncomment to run the full automation loop
    # print("4. Running automation loop...")
    # example_run_automation()
    
    print("=" * 60)
    print("Examples completed!")
    print("=" * 60)
