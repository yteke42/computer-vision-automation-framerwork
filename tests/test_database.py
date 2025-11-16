"""
Tests for database module
Connection pooling and repository tests
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import psycopg2
from psycopg2.extras import RealDictCursor
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestDatabaseManager:
    """Tests for database connection pooling"""
    
    @patch('psycopg2.pool.SimpleConnectionPool')
    def test_init_connection_pool(self, mock_pool):
        """Test initializing connection pool"""
        from src.database.connection_pool import DatabaseManager
        
        mock_pool_instance = Mock()
        mock_pool.return_value = mock_pool_instance
        
        db_manager = DatabaseManager()
        
        assert db_manager.pool is not None
        mock_pool.assert_called_once()
    
    @patch('psycopg2.pool.SimpleConnectionPool')
    def test_get_connection(self, mock_pool):
        """Test getting a connection from pool"""
        from src.database.connection_pool import DatabaseManager
        
        mock_conn = Mock()
        mock_pool_instance = Mock()
        mock_pool_instance.getconn.return_value = mock_conn
        mock_pool.return_value = mock_pool_instance
        
        db_manager = DatabaseManager()
        conn = db_manager.get_connection()
        
        assert conn == mock_conn
        mock_pool_instance.getconn.assert_called_once()
    
    @patch('psycopg2.pool.SimpleConnectionPool')
    def test_return_connection(self, mock_pool):
        """Test returning a connection to pool"""
        from src.database.connection_pool import DatabaseManager
        
        mock_conn = Mock()
        mock_pool_instance = Mock()
        mock_pool.return_value = mock_pool_instance
        
        db_manager = DatabaseManager()
        db_manager.return_connection(mock_conn)
        
        mock_pool_instance.putconn.assert_called_once_with(mock_conn)
    
    @patch('psycopg2.pool.SimpleConnectionPool')
    def test_close_pool(self, mock_pool):
        """Test closing connection pool"""
        from src.database.connection_pool import DatabaseManager
        
        mock_pool_instance = Mock()
        mock_pool.return_value = mock_pool_instance
        
        db_manager = DatabaseManager()
        db_manager.close_pool()
        
        mock_pool_instance.closeall.assert_called_once()


class TestTaskRepository:
    """Tests for task repository operations"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.mock_db_manager = Mock()
        self.mock_conn = Mock()
        self.mock_cursor = Mock()
        
        self.mock_db_manager.get_connection.return_value = self.mock_conn
        self.mock_db_manager.return_connection = Mock()
        self.mock_conn.cursor.return_value.__enter__ = Mock(return_value=self.mock_cursor)
        self.mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)
    
    def test_get_next_task_success(self):
        """Test getting next available task"""
        from src.database.task_repository import TaskManager
        
        task_data = {
            'id': 1,
            'name': 'Test Task',
            'progress': 50,
            'is_running': False
        }
        
        self.mock_cursor.fetchone.return_value = task_data
        self.mock_cursor.__class__ = RealDictCursor
        
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.get_next_task("node1")
        
        assert result is not None
        assert result['id'] == 1
        assert result['name'] == 'Test Task'
        self.mock_conn.commit.assert_called_once()
    
    def test_get_next_task_no_tasks(self):
        """Test getting next task when none available"""
        from src.database.task_repository import TaskManager
        
        self.mock_cursor.fetchone.return_value = None
        self.mock_cursor.__class__ = RealDictCursor
        
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.get_next_task("node1")
        
        assert result is None
        self.mock_conn.rollback.assert_called_once()
    
    def test_update_task_progress_success(self):
        """Test updating task progress successfully"""
        from src.database.task_repository import TaskManager
        
        self.mock_cursor.fetchone.return_value = (30,)  # Current progress
        
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.update_task_progress(1, 50)
        
        assert result is True
        self.mock_conn.commit.assert_called_once()
    
    def test_update_task_progress_validation_fail(self):
        """Test updating task progress with invalid values"""
        from src.database.task_repository import TaskManager
        
        self.mock_cursor.fetchone.return_value = (50,)  # Current progress
        
        task_manager = TaskManager(self.mock_db_manager)
        
        # Test: new progress less than current
        result = task_manager.update_task_progress(1, 30)
        assert result is False
        
        # Test: new progress is None
        result = task_manager.update_task_progress(1, None)
        assert result is False
    
    def test_update_task_progress_caps_at_100(self):
        """Test that progress is capped at 100"""
        from src.database.task_repository import TaskManager
        
        self.mock_cursor.fetchone.return_value = (80,)
        
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.update_task_progress(1, 150)
        
        assert result is True
        # Verify update was called with 100, not 150
        update_call = self.mock_cursor.execute.call_args_list[-1]
        assert update_call[0][1][0] == 100  # new_progress parameter
    
    def test_mark_task_completed(self):
        """Test marking task as completed"""
        from src.database.task_repository import TaskManager
        
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.mark_task_completed(1)
        
        assert result is True
        self.mock_conn.commit.assert_called_once()
    
    def test_mark_task_completed_with_metadata(self):
        """Test marking task as completed with metadata"""
        from src.database.task_repository import TaskManager
        
        metadata = ["item1", "item2", "item3"]
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.mark_task_completed(1, metadata)
        
        assert result is True
        self.mock_conn.commit.assert_called_once()
    
    def test_release_task(self):
        """Test releasing a task"""
        from src.database.task_repository import TaskManager
        
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.release_task(1)
        
        assert result is True
        self.mock_conn.commit.assert_called_once()
    
    def test_get_task_status(self):
        """Test getting task status statistics"""
        from src.database.task_repository import TaskManager
        
        stats = {
            'total_tasks': 100,
            'completed_tasks': 50,
            'in_progress_tasks': 30,
            'running_tasks': 20,
            'pending_post_processing': 10
        }
        
        self.mock_cursor.fetchone.return_value = stats
        self.mock_cursor.__class__ = RealDictCursor
        
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.get_task_status()
        
        assert result == stats
        assert result['total_tasks'] == 100
    
    def test_get_next_post_processing_task(self):
        """Test getting next post-processing task"""
        from src.database.task_repository import TaskManager
        
        task_data = {
            'id': 2,
            'name': 'Completed Task',
            'progress': 100,
            'is_post_processed': False
        }
        
        self.mock_cursor.fetchone.return_value = task_data
        self.mock_cursor.__class__ = RealDictCursor
        
        task_manager = TaskManager(self.mock_db_manager)
        result = task_manager.get_next_post_processing_task()
        
        assert result is not None
        assert result['progress'] == 100
        self.mock_conn.commit.assert_called_once()


class TestDatabaseConfig:
    """Tests for database configuration"""
    
    @patch.dict(os.environ, {
        'DB_HOST': 'test_host',
        'DB_PORT': '5433',
        'DB_NAME': 'test_db',
        'DB_USER': 'test_user',
        'DB_PASSWORD': 'test_pass'
    })
    def test_db_config_from_env(self):
        """Test database configuration from environment variables"""
        from src.database.config import DB_CONFIG
        
        assert DB_CONFIG['host'] == 'test_host'
        assert DB_CONFIG['port'] == '5433'
        assert DB_CONFIG['database'] == 'test_db'
        assert DB_CONFIG['user'] == 'test_user'
        assert DB_CONFIG['password'] == 'test_pass'
    
    def test_db_config_defaults(self):
        """Test database configuration defaults"""
        from src.database.config import DB_CONFIG
        
        # Clear environment to test defaults
        with patch.dict(os.environ, {}, clear=True):
            # Reload module to get defaults
            import importlib
            import src.database.config
            importlib.reload(src.database.config)
            
            # Defaults should be present
            assert 'host' in src.database.config.DB_CONFIG
            assert 'port' in src.database.config.DB_CONFIG


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
