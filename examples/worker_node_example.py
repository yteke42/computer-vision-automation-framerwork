"""
Worker node example
Example of setting up and running a worker node
"""

import sys
import os
import time
import signal

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.workers import WorkerNode, execute_task_with_monitoring
from src.database import task_repository
from src.utils.logging_config import setup_logging
import logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Global flag for graceful shutdown
running = True

def signal_handler(sig, frame):
    """Handle shutdown signals"""
    global running
    logger.info("Shutdown signal received. Stopping worker node...")
    running = False

def example_worker_node_setup():
    """Example: Set up a worker node"""
    logger.info("Example: Setting up worker node")
    
    # Initialize database
    db_manager, task_manager = task_repository.initialize()
    
    # Create worker node instance
    worker = WorkerNode()
    
    # Get node name (hostname)
    node_name = worker.get_hostname()
    logger.info(f"Worker node name: {node_name}")
    
    # Register node in database
    logger.info("Registering worker node...")
    success = worker.register_node(db_manager)
    if success:
        logger.info("✓ Worker node registered")
    else:
        logger.error("✗ Failed to register worker node")
        return None, db_manager
    
    return worker, db_manager

def example_worker_heartbeat(worker: WorkerNode, db_manager):
    """Example: Send heartbeat to keep node active"""
    logger.info("Example: Worker heartbeat")
    
    # Send heartbeat to database
    success = worker.send_heartbeat(db_manager)
    if success:
        logger.info("✓ Heartbeat sent to database")
    else:
        logger.warning("✗ Failed to send heartbeat")
    
    return success

def example_worker_loop():
    """Example: Main worker loop"""
    logger.info("Example: Worker loop")
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Initialize worker node
    result = example_worker_node_setup()
    if not result:
        return
    
    worker, db_manager = result
    node_name = worker.get_hostname()
    
    # Initialize task manager
    _, task_manager = task_repository.initialize()
    
    logger.info("Starting worker loop...")
    logger.info("Press Ctrl+C to stop")
    
    last_heartbeat = time.time()
    heartbeat_interval = 30  # Send heartbeat every 30 seconds
    
    global running
    while running:
        try:
            # Send heartbeat periodically
            if time.time() - last_heartbeat >= heartbeat_interval:
                worker.send_heartbeat(db_manager)
                last_heartbeat = time.time()
            
            # Get next available task
            task = task_manager.get_next_task(node_name)
            
            if not task:
                logger.info("No available tasks. Waiting 60 seconds...")
                time.sleep(60)
                continue
            
            logger.info(f"Processing task {task['id']}: {task['name']} (Progress: {task['progress']}%)")
            
            # Execute task with monitoring
            success = execute_task_with_monitoring(
                task['id'],
                task.get('credentials', ''),
                task['progress']
            )
            
            if success:
                logger.info(f"✓ Task {task['id']} completed successfully!")
                task_manager.mark_task_completed(task['id'])
            else:
                logger.error(f"✗ Task {task['id']} failed")
                task_manager.release_task(task['id'])
            
            # Small delay before next task
            time.sleep(5)
            
        except KeyboardInterrupt:
            logger.info("Worker loop stopped by user")
            break
        except Exception as e:
            logger.error(f"Unexpected error in worker loop: {e}")
            time.sleep(30)
    
    # Unregister node on shutdown
    logger.info("Unregistering worker node...")
    worker.unregister_node(db_manager)
    logger.info("Worker node stopped")

def example_simple_worker():
    """Example: Simple worker that processes one task"""
    logger.info("Example: Simple worker")
    
    # Initialize worker node
    result = example_worker_node_setup()
    if not result:
        return
    
    worker, db_manager = result
    node_name = worker.get_hostname()
    
    # Initialize task manager
    _, task_manager = task_repository.initialize()
    
    # Get next task
    task = task_manager.get_next_task(node_name)
    
    if task:
        logger.info(f"Got task: {task['name']} (ID: {task['id']})")
        
        # Execute task
        success = execute_task_with_monitoring(
            task['id'],
            task.get('credentials', ''),
            task['progress']
        )
        
        if success:
            logger.info("✓ Task completed")
            task_manager.mark_task_completed(task['id'])
        else:
            logger.error("✗ Task failed")
            task_manager.release_task(task['id'])
    else:
        logger.info("No tasks available")
    
    # Unregister node
    worker.unregister_node(db_manager)

if __name__ == "__main__":
    print("=" * 60)
    print("Worker Node Examples")
    print("=" * 60)
    print()
    
    import argparse
    parser = argparse.ArgumentParser(description='Worker node example')
    parser.add_argument('--mode', choices=['simple', 'loop'], default='simple',
                       help='Worker mode: simple (one task) or loop (continuous)')
    args = parser.parse_args()
    
    if args.mode == 'loop':
        print("Starting worker loop (continuous processing)...")
        print("Press Ctrl+C to stop")
        print()
        example_worker_loop()
    else:
        print("Running simple worker (one task)...")
        print()
        example_simple_worker()
    
    print()
    print("=" * 60)
    print("Worker node example completed!")
    print("=" * 60)

