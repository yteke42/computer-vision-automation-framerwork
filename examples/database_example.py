"""
Database operations example
Examples of using database components for task management
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import task_repository, connection_pool, config
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def example_database_connection():
    """Example: Database connection"""
    logger.info("Example: Database connection")
    
    # Initialize database manager
    db_manager = connection_pool.DatabaseManager()
    
    # Get a connection
    conn = db_manager.get_connection()
    if conn:
        logger.info("✓ Database connection established")
        
        # Use connection...
        # (In practice, use TaskManager methods instead of raw connections)
        
        # Return connection to pool
        db_manager.return_connection(conn)
        logger.info("✓ Connection returned to pool")
    else:
        logger.error("✗ Failed to connect to database")
        logger.error("Make sure:")
        logger.error("  1. PostgreSQL is running")
        logger.error("  2. Database is created")
        logger.error("  3. .env file has correct credentials")
    
    return conn is not None

def example_task_operations():
    """Example: Task CRUD operations"""
    logger.info("Example: Task operations")
    
    # Initialize task manager
    db_manager, task_manager = task_repository.initialize()
    
    # 1. Add a task
    logger.info("Adding a new task...")
    success, message = task_manager.add_task(
        name="Example-Task-DB-001",
        credentials="user:pass123",
        notes="Example task for database operations"
    )
    if success:
        logger.info(f"✓ {message}")
    else:
        logger.error(f"✗ {message}")
        return
    
    # 2. Get all tasks
    logger.info("Retrieving all tasks...")
    tasks = task_manager.get_all_tasks()
    logger.info(f"Found {len(tasks)} tasks")
    
    # 3. Get specific task
    if tasks:
        task_id = tasks[0]['id']
        logger.info(f"Getting task {task_id}...")
        task = task_manager.get_task_by_id(task_id)
        if task:
            logger.info(f"✓ Task found: {task['name']} (Progress: {task['progress']}%)")
    
    # 4. Update task progress
    if tasks:
        task_id = tasks[0]['id']
        logger.info(f"Updating task {task_id} progress...")
        success = task_manager.update_task_progress(task_id, 50)
        if success:
            logger.info(f"✓ Progress updated to 50%")
    
    # 5. Update task field
    if tasks:
        task_id = tasks[0]['id']
        logger.info(f"Updating task {task_id} status...")
        success, message = task_manager.update_task_field(task_id, 'status', 'running')
        if success:
            logger.info(f"✓ {message}")
    
    # 6. Update multiple fields
    if tasks:
        task_id = tasks[0]['id']
        logger.info(f"Updating multiple fields for task {task_id}...")
        updates = {
            'progress': 75,
            'status': 'running',
            'notes': 'Updated via example script'
        }
        success, message = task_manager.update_task_multiple_fields(task_id, updates)
        if success:
            logger.info(f"✓ {message}")
    
    # 7. Get statistics
    logger.info("Getting statistics...")
    stats = task_manager.get_statistics()
    logger.info(f"Statistics:")
    logger.info(f"  Total tasks: {stats.get('total_tasks', 0)}")
    logger.info(f"  Completed: {stats.get('completed_tasks', 0)}")
    logger.info(f"  Running: {stats.get('running_tasks', 0)}")
    logger.info(f"  Pending: {stats.get('pending_tasks', 0)}")
    
    # 8. Search tasks
    logger.info("Searching tasks...")
    results = task_manager.search_tasks("Example")
    logger.info(f"Found {len(results)} tasks matching 'Example'")
    
    # 9. Mark task as completed
    if tasks:
        task_id = tasks[0]['id']
        logger.info(f"Marking task {task_id} as completed...")
        success = task_manager.mark_task_completed(task_id, metadata=["example", "data"])
        if success:
            logger.info(f"✓ Task marked as completed")
    
    # 10. Release task
    if tasks:
        task_id = tasks[0]['id']
        logger.info(f"Releasing task {task_id}...")
        success = task_manager.release_task(task_id)
        if success:
            logger.info(f"✓ Task released")
    
    # 11. Delete task (optional - commented out to keep example data)
    # if tasks:
    #     task_id = tasks[0]['id']
    #     logger.info(f"Deleting task {task_id}...")
    #     success, message = task_manager.delete_task(task_id)
    #     if success:
    #         logger.info(f"✓ {message}")

def example_task_distribution():
    """Example: Task distribution (getting next task)"""
    logger.info("Example: Task distribution")
    
    # Initialize task manager
    db_manager, task_manager = task_repository.initialize()
    
    # Get next available task for a node
    node_name = "example-node-001"
    logger.info(f"Getting next task for node: {node_name}")
    
    task = task_manager.get_next_task(node_name)
    if task:
        logger.info(f"✓ Task assigned: {task['name']} (ID: {task['id']})")
        logger.info(f"  Progress: {task['progress']}%")
        logger.info(f"  Status: {task['status']}")
        
        # Process task...
        # (In real usage, you would run automation here)
        
        # Release task when done (or mark as completed)
        # task_manager.release_task(task['id'])
    else:
        logger.info("✗ No available tasks")

def example_post_processing():
    """Example: Post-processing tasks"""
    logger.info("Example: Post-processing")
    
    # Initialize task manager
    db_manager, task_manager = task_repository.initialize()
    
    # Get next post-processing task
    logger.info("Getting next post-processing task...")
    task = task_manager.get_next_post_processing_task()
    
    if task:
        logger.info(f"✓ Post-processing task: {task['name']} (ID: {task['id']})")
        logger.info(f"  Progress: {task['progress']}%")
        
        # Perform post-processing...
        # (In real usage, you would extract data, generate reports, etc.)
        
        # Mark post-processing as completed
        success = task_manager.mark_post_processing_completed(
            task['id'],
            updated_metadata=["post-processed", "example"]
        )
        if success:
            logger.info(f"✓ Post-processing completed")
    else:
        logger.info("✗ No tasks ready for post-processing")

if __name__ == "__main__":
    print("=" * 60)
    print("Database Operations Examples")
    print("=" * 60)
    print()
    print("Make sure your database is configured in .env file")
    print()
    
    # Example 1: Database connection
    print("1. Database connection...")
    if not example_database_connection():
        print("Failed to connect. Please check your database configuration.")
        exit(1)
    print()
    
    # Example 2: Task operations
    print("2. Task operations...")
    example_task_operations()
    print()
    
    # Example 3: Task distribution
    print("3. Task distribution...")
    example_task_distribution()
    print()
    
    # Example 4: Post-processing
    print("4. Post-processing...")
    example_post_processing()
    print()
    
    print("=" * 60)
    print("Database examples completed!")
    print("=" * 60)

