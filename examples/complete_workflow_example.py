"""
Complete workflow example
End-to-end example showing the full automation workflow
"""

import sys
import os
import time

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import task_repository
from src.workers import WorkerNode, execute_task_with_monitoring
from src.utils.logging_config import setup_logging
import logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

def complete_workflow_example():
    """
    Complete workflow example:
    1. Set up database and add tasks
    2. Start worker node
    3. Process tasks
    4. Monitor progress
    5. Handle completion
    """
    logger.info("=" * 60)
    logger.info("Complete Workflow Example")
    logger.info("=" * 60)
    
    # Step 1: Initialize database
    logger.info("\n[Step 1] Initializing database...")
    db_manager, task_manager = task_repository.initialize()
    logger.info("✓ Database initialized")
    
    # Step 2: Add example tasks
    logger.info("\n[Step 2] Adding example tasks...")
    tasks_to_add = [
        ("Task-001", "user1:pass1", "First example task"),
        ("Task-002", "user2:pass2", "Second example task"),
        ("Task-003", "user3:pass3", "Third example task"),
    ]
    
    added_tasks = []
    for name, credentials, notes in tasks_to_add:
        success, message = task_manager.add_task(name, credentials, notes)
        if success:
            logger.info(f"✓ {message}")
            added_tasks.append(name)
        else:
            logger.error(f"✗ {message}")
    
    logger.info(f"Added {len(added_tasks)} tasks")
    
    # Step 3: Set up worker node
    logger.info("\n[Step 3] Setting up worker node...")
    worker = WorkerNode()
    node_name = worker.get_hostname()
    logger.info(f"Worker node: {node_name}")
    
    if worker.register_node(db_manager):
        logger.info("✓ Worker node registered")
    else:
        logger.error("✗ Failed to register worker node")
        return
    
    # Step 4: Process tasks
    logger.info("\n[Step 4] Processing tasks...")
    logger.info("This will process tasks until all are completed or stopped")
    logger.info("Press Ctrl+C to stop early")
    
    try:
        processed_count = 0
        max_tasks = 10  # Limit for example
        
        while processed_count < max_tasks:
            # Get next task
            task = task_manager.get_next_task(node_name)
            
            if not task:
                logger.info("No more tasks available. Waiting...")
                time.sleep(10)
                
                # Check if all tasks are completed
                stats = task_manager.get_statistics()
                if stats.get('pending_tasks', 0) == 0:
                    logger.info("All tasks completed!")
                    break
                continue
            
            logger.info(f"\n--- Processing Task {task['id']}: {task['name']} ---")
            logger.info(f"Progress: {task['progress']}%")
            logger.info(f"Status: {task['status']}")
            
            # Execute task
            logger.info("Executing task...")
            success = execute_task_with_monitoring(
                task['id'],
                task.get('credentials', ''),
                task['progress']
            )
            
            if success:
                logger.info(f"✓ Task {task['id']} completed successfully!")
                task_manager.mark_task_completed(task['id'])
                processed_count += 1
            else:
                logger.error(f"✗ Task {task['id']} failed")
                task_manager.release_task(task['id'])
            
            # Small delay
            time.sleep(2)
    
    except KeyboardInterrupt:
        logger.info("\nWorkflow stopped by user")
    
    # Step 5: Final statistics
    logger.info("\n[Step 5] Final statistics...")
    stats = task_manager.get_statistics()
    logger.info("Task Statistics:")
    logger.info(f"  Total tasks: {stats.get('total_tasks', 0)}")
    logger.info(f"  Completed: {stats.get('completed_tasks', 0)}")
    logger.info(f"  Running: {stats.get('running_tasks', 0)}")
    logger.info(f"  Pending: {stats.get('pending_tasks', 0)}")
    logger.info(f"  Ready for post-processing: {stats.get('post_processing_ready', 0)}")
    
    # Step 6: Cleanup
    logger.info("\n[Step 6] Cleaning up...")
    worker.unregister_node(db_manager)
    logger.info("✓ Worker node unregistered")
    
    logger.info("\n" + "=" * 60)
    logger.info("Complete workflow example finished!")
    logger.info("=" * 60)

def quick_start_example():
    """
    Quick start example - minimal setup
    """
    logger.info("Quick Start Example")
    logger.info("-" * 60)
    
    # Initialize
    db_manager, task_manager = task_repository.initialize()
    worker = WorkerNode()
    worker.register_node(db_manager)
    node_name = worker.get_hostname()
    
    # Process one task
    task = task_manager.get_next_task(node_name)
    if task:
        logger.info(f"Processing: {task['name']}")
        success = execute_task_with_monitoring(
            task['id'],
            task.get('credentials', ''),
            task['progress']
        )
        if success:
            task_manager.mark_task_completed(task['id'])
    
    worker.unregister_node(db_manager)
    logger.info("Quick start example completed!")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Complete workflow example')
    parser.add_argument('--mode', choices=['complete', 'quick'], default='complete',
                       help='Example mode: complete (full workflow) or quick (minimal)')
    args = parser.parse_args()
    
    print("=" * 60)
    print("Complete Workflow Example")
    print("=" * 60)
    print()
    print("This example demonstrates the full automation workflow:")
    print("  1. Database initialization")
    print("  2. Task creation")
    print("  3. Worker node setup")
    print("  4. Task processing")
    print("  5. Progress monitoring")
    print("  6. Completion handling")
    print()
    
    if args.mode == 'quick':
        print("Running quick start example...")
        print()
        quick_start_example()
    else:
        print("Running complete workflow example...")
        print("Make sure:")
        print("  - Database is configured and running")
        print("  - Required applications are available (if needed)")
        print("  - Templates are in place (if using template matching)")
        print()
        
        response = input("Continue? (yes/no): ")
        if response.lower() == 'yes':
            print()
            complete_workflow_example()
        else:
            print("Example cancelled.")

