"""
Task repository
CRUD operations for task management
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import logging
import json
from typing import Optional, Dict, List, Any, Tuple
from .connection_pool import DatabaseManager
from .config import APP_CONFIG

logger = logging.getLogger(__name__)

class TaskManager:
    """Handles task-related database operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def get_next_task(self, node_name: str) -> Optional[Dict[str, Any]]:
        """
        Get the next available task for processing
        Uses SELECT FOR UPDATE SKIP LOCKED to prevent race conditions
        
        Args:
            node_name: Name of the node requesting the task
            
        Returns:
            Task dictionary or None if no tasks available
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Start transaction
                cur.execute("BEGIN")
                
                # Find next available task for processing
                cur.execute("""
                    SELECT * FROM tasks 
                    WHERE is_running = FALSE 
                    AND progress < 100 
                    AND is_ready = TRUE
                    ORDER BY id ASC
                    FOR UPDATE SKIP LOCKED
                    LIMIT 1
                """)
                
                task = cur.fetchone()
                
                if task:
                    # Mark task as running and assign node
                    cur.execute("""
                        UPDATE tasks 
                        SET is_running = TRUE, node_name = %s
                        WHERE id = %s
                    """, (node_name, task['id']))
                    
                    conn.commit()
                    logger.info(f"Task {task['name']} (ID: {task['id']}) assigned to {node_name}")
                    return dict(task)
                else:
                    conn.rollback()
                    logger.info("No available tasks for processing")
                    return None
                    
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error getting next task: {e}")
            raise
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def get_next_post_processing_task(self) -> Optional[Dict[str, Any]]:
        """
        Get the next available task for post-processing
        (e.g., data extraction, cleanup)
        
        Returns:
            Task dictionary or None if no tasks available
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Start transaction
                cur.execute("BEGIN")
                
                # Find next available task for post-processing
                cur.execute("""
                    SELECT * FROM tasks 
                    WHERE is_running = FALSE 
                    AND progress = 100 
                    AND is_post_processed = FALSE
                    AND is_completed = FALSE
                    ORDER BY id ASC
                    FOR UPDATE SKIP LOCKED
                    LIMIT 1
                """)
                
                task = cur.fetchone()
                
                if task:
                    # Mark task as running
                    cur.execute("""
                        UPDATE tasks 
                        SET is_running = TRUE 
                        WHERE id = %s
                    """, (task['id'],))
                    
                    conn.commit()
                    logger.info(f"Task {task['name']} (ID: {task['id']}) marked as running for post-processing")
                    return dict(task)
                else:
                    conn.rollback()
                    logger.info("No available tasks for post-processing")
                    return None
                    
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error getting next post-processing task: {e}")
            raise
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def update_task_progress(self, task_id: int, new_progress: int) -> bool:
        """
        Update task progress with validation
        
        Args:
            task_id: ID of the task
            new_progress: New progress value (0-100)
            
        Returns:
            True if successful, False otherwise
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor() as cur:
                # First, get the current progress from database
                cur.execute("SELECT progress FROM tasks WHERE id = %s", (task_id,))
                result = cur.fetchone()
                if not result:
                    logger.error(f"Task {task_id} not found in database")
                    return False
                
                current_progress = result[0]
                
                # Validation checks
                if new_progress is None:
                    logger.warning(f"Progress update failed (None). Skipping update.")
                    return False
                    
                if new_progress > 100:
                    logger.warning(f"Detected progress {new_progress} is greater than 100. Capping at 100.")
                    new_progress = 100
                
                if new_progress < current_progress:
                    logger.warning(f"Detected progress {new_progress} is less than current progress {current_progress}. Skipping update.")
                    return False
                
                if new_progress == current_progress:
                    logger.debug(f"Progress unchanged ({new_progress}). Skipping update.")
                    return True
                
                # All validations passed, update the database
                cur.execute("""
                    UPDATE tasks 
                    SET progress = %s 
                    WHERE id = %s
                """, (new_progress, task_id))
                
                conn.commit()
                logger.info(f"Task {task_id} progress updated from {current_progress} to {new_progress}")
                return True
                
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error updating task progress: {e}")
            return False
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def mark_task_completed(self, task_id: int, metadata: List[str] = None) -> bool:
        """
        Mark task as completed (progress 100 reached)
        Sets is_running = FALSE and is_post_processed = FALSE
        
        Args:
            task_id: ID of the task
            metadata: Optional metadata list to store (e.g., extracted data)
            
        Returns:
            True if successful, False otherwise
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor() as cur:
                if metadata:
                    # Convert metadata list to JSONB
                    metadata_json = json.dumps(metadata)
                    cur.execute("""
                        UPDATE tasks 
                        SET is_running = FALSE, 
                            is_post_processed = FALSE,
                            metadata = %s
                        WHERE id = %s
                    """, (metadata_json, task_id))
                else:
                    cur.execute("""
                        UPDATE tasks 
                        SET is_running = FALSE, 
                            is_post_processed = FALSE
                        WHERE id = %s
                    """, (task_id,))
                
                conn.commit()
                logger.info(f"Task {task_id} marked as completed")
                return True
                
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error marking task as completed: {e}")
            return False
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def mark_post_processing_completed(self, task_id: int, updated_metadata: List[str] = None) -> bool:
        """
        Mark post-processing as completed
        Sets is_running = FALSE and is_post_processed = TRUE
        
        Args:
            task_id: ID of the task
            updated_metadata: Optional updated metadata list
            
        Returns:
            True if successful, False otherwise
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor() as cur:
                if updated_metadata:
                    # Convert metadata list to JSONB
                    metadata_json = json.dumps(updated_metadata)
                    cur.execute("""
                        UPDATE tasks 
                        SET is_running = FALSE, 
                            is_post_processed = TRUE,
                            metadata = %s
                        WHERE id = %s
                    """, (metadata_json, task_id))
                else:
                    cur.execute("""
                        UPDATE tasks 
                        SET is_running = FALSE, 
                            is_post_processed = TRUE
                        WHERE id = %s
                    """, (task_id,))
                
                conn.commit()
                logger.info(f"Task {task_id} post-processing completed")
                return True
                
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error marking post-processing as completed: {e}")
            return False
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def release_task(self, task_id: int) -> bool:
        """
        Release a task (set is_running = FALSE and clear node_name)
        
        Args:
            task_id: ID of the task to release
            
        Returns:
            True if successful, False otherwise
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE tasks 
                    SET is_running = FALSE, node_name = NULL
                    WHERE id = %s
                """, (task_id,))
                
                conn.commit()
                logger.info(f"Task {task_id} released")
                return True
                
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error releasing task: {e}")
            return False
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def get_task_status(self) -> Dict[str, Any]:
        """
        Get overall task status statistics
        
        Returns:
            Dictionary with task statistics
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        COUNT(*) as total_tasks,
                        COUNT(CASE WHEN progress = 100 THEN 1 END) as completed_tasks,
                        COUNT(CASE WHEN progress < 100 THEN 1 END) as in_progress_tasks,
                        COUNT(CASE WHEN is_running = TRUE THEN 1 END) as running_tasks,
                        COUNT(CASE WHEN is_post_processed = FALSE AND progress = 100 THEN 1 END) as pending_post_processing
                    FROM tasks
                """)
                
                result = cur.fetchone()
                return dict(result) if result else {}
                
        except Exception as e:
            logger.error(f"Error getting task status: {e}")
            return {}
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def get_all_tasks(self) -> List[Dict[str, Any]]:
        """
        Get all tasks from database
        
        Returns:
            List of task dictionaries
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT * FROM tasks
                    ORDER BY is_running DESC, id ASC
                """)
                tasks = cur.fetchall()
                return [dict(task) for task in tasks]
        except Exception as e:
            logger.error(f"Error getting all tasks: {e}")
            return []
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def get_task_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        """
        Get specific task by ID
        
        Args:
            task_id: ID of the task
            
        Returns:
            Task dictionary or None if not found
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
                task = cur.fetchone()
                return dict(task) if task else None
        except Exception as e:
            logger.error(f"Error getting task by ID: {e}")
            return None
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def add_task(self, name: str, credentials: str, notes: Optional[str] = None) -> Tuple[bool, str]:
        """
        Add new task to database
        
        Args:
            name: Task name
            credentials: Task credentials
            notes: Optional notes
            
        Returns:
            Tuple of (success, message)
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO tasks (name, credentials, notes, progress, status, is_ready)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (name, credentials, notes, 0, 'pending', True))
                conn.commit()
                return True, f"Task {name} added successfully!"
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error adding task: {e}")
            return False, f"Error adding task: {e}"
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def delete_task(self, task_id: int) -> Tuple[bool, str]:
        """
        Delete task from database
        
        Args:
            task_id: ID of the task to delete
            
        Returns:
            Tuple of (success, message)
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor() as cur:
                cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
                if cur.rowcount == 0:
                    return False, "Task not found"
                conn.commit()
                return True, f"Task {task_id} deleted successfully!"
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error deleting task: {e}")
            return False, f"Error deleting task: {e}"
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def update_task_field(self, task_id: int, field: str, value: Any) -> Tuple[bool, str]:
        """
        Update specific field of a task
        
        Args:
            task_id: ID of the task
            field: Field name to update
            value: New value
            
        Returns:
            Tuple of (success, message)
        """
        conn = None
        try:
            # Validate field name to prevent SQL injection
            allowed_fields = ['name', 'credentials', 'progress', 'status', 'is_running', 
                           'is_ready', 'is_post_processed', 'is_completed', 'node_name', 'notes']
            if field not in allowed_fields:
                return False, "Invalid field name"
            
            # Type conversion
            if field == 'progress':
                value = int(value)
                if value < 0 or value > 100:
                    return False, "Progress must be between 0 and 100"
            elif field in ['is_running', 'is_ready', 'is_post_processed', 'is_completed']:
                if str(value).lower() in ['true', '1', 'yes']:
                    value = True
                elif str(value).lower() in ['false', '0', 'no']:
                    value = False
                else:
                    return False, f"Invalid boolean value for {field}"
            
            conn = self.db_manager.get_connection()
            with conn.cursor() as cur:
                cur.execute(f"UPDATE tasks SET {field} = %s WHERE id = %s", (value, task_id))
                if cur.rowcount == 0:
                    return False, "Task not found"
                conn.commit()
                return True, f"Task {task_id} {field} updated successfully!"
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error updating task field: {e}")
            return False, f"Error updating task: {e}"
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def update_task_multiple_fields(self, task_id: int, updates: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Update multiple fields of a task at once
        
        Args:
            task_id: ID of the task
            updates: Dictionary of field:value pairs
            
        Returns:
            Tuple of (success, message)
        """
        conn = None
        try:
            allowed_fields = ['name', 'credentials', 'progress', 'status', 'is_running', 
                           'is_ready', 'is_post_processed', 'is_completed', 'node_name', 'notes']
            
            # Validate all fields first
            for field in updates.keys():
                if field not in allowed_fields:
                    return False, f"Invalid field name: {field}"
            
            # Process values
            processed_updates = {}
            for field, value in updates.items():
                if field == 'progress':
                    processed_updates[field] = int(value)
                    if processed_updates[field] < 0 or processed_updates[field] > 100:
                        return False, "Progress must be between 0 and 100"
                elif field in ['is_running', 'is_ready', 'is_post_processed', 'is_completed']:
                    if str(value).lower() in ['true', '1', 'yes']:
                        processed_updates[field] = True
                    elif str(value).lower() in ['false', '0', 'no']:
                        processed_updates[field] = False
                    else:
                        return False, f"Invalid boolean value for {field}"
                else:
                    processed_updates[field] = value
            
            conn = self.db_manager.get_connection()
            with conn.cursor() as cur:
                set_clauses = [f"{field} = %s" for field in processed_updates.keys()]
                values = list(processed_updates.values())
                values.append(task_id)
                
                query = f"UPDATE tasks SET {', '.join(set_clauses)} WHERE id = %s"
                cur.execute(query, values)
                
                if cur.rowcount == 0:
                    return False, "Task not found"
                conn.commit()
                return True, f"Task {task_id} updated successfully with {len(processed_updates)} fields!"
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error updating task multiple fields: {e}")
            return False, f"Error updating task: {e}"
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get task statistics for dashboard
        
        Returns:
            Dictionary with statistics
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        COUNT(*) as total_tasks,
                        COUNT(CASE WHEN progress = 100 THEN 1 END) as completed_tasks,
                        COUNT(CASE WHEN is_running = TRUE THEN 1 END) as running_tasks,
                        COUNT(CASE WHEN progress < 100 AND is_running = FALSE THEN 1 END) as pending_tasks,
                        COUNT(CASE WHEN progress = 100 AND is_post_processed = FALSE THEN 1 END) as post_processing_ready
                    FROM tasks
                """)
                result = cur.fetchone()
                return dict(result) if result else {
                    'total_tasks': 0,
                    'completed_tasks': 0,
                    'running_tasks': 0,
                    'pending_tasks': 0,
                    'post_processing_ready': 0
                }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {
                'total_tasks': 0,
                'completed_tasks': 0,
                'running_tasks': 0,
                'pending_tasks': 0,
                'post_processing_ready': 0
            }
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def search_tasks(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Search for tasks by name or metadata
        
        Args:
            search_term: Search term
            
        Returns:
            List of matching task dictionaries
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT * FROM tasks
                    WHERE name ILIKE %s
                       OR notes ILIKE %s
                       OR metadata::text ILIKE %s
                    ORDER BY id ASC
                """, (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
                tasks = cur.fetchall()
                return [dict(task) for task in tasks]
        except Exception as e:
            logger.error(f"Error searching tasks: {e}")
            return []
        finally:
            if conn:
                self.db_manager.return_connection(conn)
    
    def get_all_nodes(self) -> List[Dict[str, Any]]:
        """
        Get all worker nodes
        
        Returns:
            List of node dictionaries
        """
        conn = None
        try:
            conn = self.db_manager.get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM nodes ORDER BY name ASC")
                nodes = cur.fetchall()
                return [dict(node) for node in nodes]
        except Exception as e:
            logger.error(f"Error getting nodes: {e}")
            return []
        finally:
            if conn:
                self.db_manager.return_connection(conn)

# Global instances (will be initialized in __init__.py)
db_manager = None
task_manager = None

def initialize():
    """Initialize database manager and task manager"""
    global db_manager, task_manager
    if db_manager is None:
        db_manager = DatabaseManager()
    if task_manager is None:
        task_manager = TaskManager(db_manager)
    return db_manager, task_manager
