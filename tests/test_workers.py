"""
Tests for workers module
Worker node and task executor tests
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import socket
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestWorkerNode:
    """Tests for worker node functionality"""
    
    def test_get_hostname(self):
        """Test getting hostname"""
        from src.workers.worker_node import WorkerNode
        
        hostname = WorkerNode.get_hostname()
        
        assert hostname is not None
        assert isinstance(hostname, str)
        assert hostname == socket.gethostname()
    
    def test_worker_node_init_default(self):
        """Test worker node initialization with default name"""
        from src.workers.worker_node import WorkerNode
        
        node = WorkerNode()
        
        assert node.node_name == socket.gethostname()
        assert node.is_active is True
    
    def test_worker_node_init_custom_name(self):
        """Test worker node initialization with custom name"""
        from src.workers.worker_node import WorkerNode
        
        node = WorkerNode(node_name="custom-node")
        
        assert node.node_name == "custom-node"
        assert node.is_active is True
    
    def test_get_node_name(self):
        """Test getting node name"""
        from src.workers.worker_node import WorkerNode
        
        node = WorkerNode(node_name="test-node")
        
        assert node.get_node_name() == "test-node"
    
    def test_update_heartbeat(self):
        """Test updating heartbeat"""
        from src.workers.worker_node import WorkerNode
        import time
        
        node = WorkerNode()
        initial_time = node.last_heartbeat
        
        time.sleep(0.01)  # Small delay
        node.update_heartbeat()
        
        assert node.last_heartbeat > initial_time
    
    def test_register_node(self):
        """Test registering node in database"""
        from src.workers.worker_node import WorkerNode
        
        mock_db_manager = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        mock_db_manager.get_connection.return_value = mock_conn
        mock_db_manager.return_connection = Mock()
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)
        
        node = WorkerNode(node_name="test-node")
        result = node.register_node(mock_db_manager)
        
        assert result is True
        mock_conn.commit.assert_called_once()
    
    def test_unregister_node(self):
        """Test unregistering node from database"""
        from src.workers.worker_node import WorkerNode
        
        mock_db_manager = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        mock_db_manager.get_connection.return_value = mock_conn
        mock_db_manager.return_connection = Mock()
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)
        
        node = WorkerNode(node_name="test-node")
        result = node.unregister_node(mock_db_manager)
        
        assert result is True
        mock_conn.commit.assert_called_once()
    
    def test_send_heartbeat(self):
        """Test sending heartbeat to database"""
        from src.workers.worker_node import WorkerNode
        
        mock_db_manager = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        mock_db_manager.get_connection.return_value = mock_conn
        mock_db_manager.return_connection = Mock()
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)
        
        node = WorkerNode(node_name="test-node")
        result = node.send_heartbeat(mock_db_manager)
        
        assert result is True
        mock_conn.commit.assert_called_once()


class TestTaskExecutor:
    """Tests for task execution functionality"""
    
    @patch('src.automation.session_manager.initialize_session')
    def test_execute_session_initialization_success(self, mock_init):
        """Test successful session initialization"""
        from src.workers.task_executor import execute_session_initialization
        
        mock_init.return_value = True
        
        result = execute_session_initialization("test_credentials")
        
        assert result is True
        mock_init.assert_called_once_with("test_credentials")
    
    @patch('src.automation.session_manager.initialize_session')
    def test_execute_session_initialization_failure(self, mock_init):
        """Test failed session initialization"""
        from src.workers.task_executor import execute_session_initialization
        
        mock_init.side_effect = Exception("Initialization failed")
        
        result = execute_session_initialization("test_credentials")
        
        assert result is False
    
    @patch('subprocess.Popen')
    @patch('src.database.task_manager.db_manager.get_connection')
    def test_execute_task_workflow_success(self, mock_get_conn, mock_popen):
        """Test successful task workflow execution"""
        from src.workers.task_executor import execute_task_workflow
        
        # Mock process
        mock_process = Mock()
        mock_process.poll.side_effect = [None, None, 0]  # Running, then exits
        mock_process.wait = Mock()
        mock_popen.return_value = mock_process
        
        # Mock database
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_get_conn.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)
        mock_cursor.fetchone.return_value = (100,)  # Completed
        
        with patch('os.path.exists', return_value=True):
            with patch('time.sleep'):  # Speed up test
                result = execute_task_workflow(1, 50)
        
        assert result is True
    
    @patch('subprocess.Popen')
    def test_execute_task_workflow_script_not_found(self, mock_popen):
        """Test task workflow when script not found"""
        from src.workers.task_executor import execute_task_workflow
        
        with patch('os.path.exists', return_value=False):
            result = execute_task_workflow(1, 50)
        
        assert result is False
        mock_popen.assert_not_called()
    
    @patch('subprocess.Popen')
    @patch('src.database.task_manager.db_manager.get_connection')
    def test_execute_task_workflow_progress_monitoring(self, mock_get_conn, mock_popen):
        """Test task workflow progress monitoring"""
        from src.workers.task_executor import execute_task_workflow
        
        # Mock process that runs for a while
        call_count = 0
        def poll_side_effect():
            nonlocal call_count
            call_count += 1
            return None if call_count < 5 else 0
        
        mock_process = Mock()
        mock_process.poll.side_effect = poll_side_effect
        mock_process.wait = Mock()
        mock_popen.return_value = mock_process
        
        # Mock database with progress updates
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_get_conn.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
        mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)
        mock_cursor.fetchone.return_value = (75,)  # Progress updated
        
        with patch('os.path.exists', return_value=True):
            with patch('time.sleep'):  # Speed up test
                with patch('time.time', side_effect=[0, 35, 70]):  # Simulate time passing
                    result = execute_task_workflow(1, 50)
        
        # Should check progress during execution
        assert mock_cursor.execute.called


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

