"""
Tests for utility modules
Validators, process monitor, memory manager, error handler tests
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import gc
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestValidators:
    """Tests for input validation utilities"""
    
    def test_validate_progress_valid(self):
        """Test validating valid progress value"""
        from src.utils.validators import validate_progress
        
        is_valid, progress = validate_progress(50, current_progress=30)
        
        assert is_valid is True
        assert progress == 50
    
    def test_validate_progress_none(self):
        """Test validating None progress"""
        from src.utils.validators import validate_progress
        
        is_valid, progress = validate_progress(None, current_progress=30)
        
        assert is_valid is False
        assert progress is None
    
    def test_validate_progress_negative(self):
        """Test validating negative progress"""
        from src.utils.validators import validate_progress
        
        is_valid, progress = validate_progress(-10, current_progress=30)
        
        assert is_valid is False
    
    def test_validate_progress_exceeds_max(self):
        """Test validating progress that exceeds maximum"""
        from src.utils.validators import validate_progress
        
        is_valid, progress = validate_progress(150, current_progress=30, max_progress=100)
        
        assert is_valid is True
        assert progress == 100  # Capped at max
    
    def test_validate_progress_decreases(self):
        """Test validating progress that decreases"""
        from src.utils.validators import validate_progress
        
        is_valid, progress = validate_progress(20, current_progress=30)
        
        assert is_valid is False
    
    def test_validate_progress_unchanged(self):
        """Test validating unchanged progress"""
        from src.utils.validators import validate_progress
        
        is_valid, progress = validate_progress(30, current_progress=30)
        
        assert is_valid is False  # Should skip update
    
    def test_validate_task_id_valid(self):
        """Test validating valid task ID"""
        from src.utils.validators import validate_task_id
        
        assert validate_task_id(1) is True
        assert validate_task_id(100) is True
    
    def test_validate_task_id_invalid(self):
        """Test validating invalid task IDs"""
        from src.utils.validators import validate_task_id
        
        assert validate_task_id(None) is False
        assert validate_task_id(0) is False
        assert validate_task_id(-1) is False
        assert validate_task_id("1") is False
    
    def test_validate_credentials_valid(self):
        """Test validating valid credentials"""
        from src.utils.validators import validate_credentials
        
        assert validate_credentials("username:password") is True
    
    def test_validate_credentials_invalid(self):
        """Test validating invalid credentials"""
        from src.utils.validators import validate_credentials
        
        assert validate_credentials(None) is False
        assert validate_credentials("") is False
        assert validate_credentials("   ") is False
    
    def test_validate_node_name_valid(self):
        """Test validating valid node name"""
        from src.utils.validators import validate_node_name
        
        assert validate_node_name("node1") is True
        assert validate_node_name("worker-01") is True
    
    def test_validate_node_name_invalid(self):
        """Test validating invalid node names"""
        from src.utils.validators import validate_node_name
        
        assert validate_node_name(None) is False
        assert validate_node_name("") is False
        assert validate_node_name("   ") is False


class TestProcessMonitor:
    """Tests for process monitoring utilities"""
    
    @patch('psutil.process_iter')
    def test_is_process_running_found(self, mock_iter):
        """Test checking if process is running when found"""
        from src.utils.process_monitor import is_process_running
        
        mock_proc = Mock()
        mock_proc.info = {'name': 'TargetApplication.exe', 'pid': 1234}
        mock_iter.return_value = [mock_proc]
        
        result = is_process_running("TargetApplication.exe")
        
        assert result is True
    
    @patch('psutil.process_iter')
    def test_is_process_running_not_found(self, mock_iter):
        """Test checking if process is running when not found"""
        from src.utils.process_monitor import is_process_running
        
        mock_proc = Mock()
        mock_proc.info = {'name': 'OtherApp.exe', 'pid': 1234}
        mock_iter.return_value = [mock_proc]
        
        result = is_process_running("TargetApplication.exe")
        
        assert result is False
    
    @patch('psutil.process_iter')
    def test_get_process_info(self, mock_iter):
        """Test getting process information"""
        from src.utils.process_monitor import get_process_info
        
        mock_proc = Mock()
        mock_memory = Mock()
        mock_memory.rss = 100 * 1024 * 1024  # 100 MB
        mock_proc.info = {
            'name': 'TargetApplication.exe',
            'pid': 1234,
            'status': 'running',
            'memory_info': mock_memory,
            'cpu_percent': 25.5
        }
        mock_iter.return_value = [mock_proc]
        
        result = get_process_info("TargetApplication.exe")
        
        assert result is not None
        assert result['name'] == 'TargetApplication.exe'
        assert result['pid'] == 1234
        assert result['memory_mb'] == 100.0
    
    @patch('psutil.process_iter')
    def test_wait_for_process_success(self, mock_iter):
        """Test waiting for process to start"""
        from src.utils.process_monitor import wait_for_process
        
        # First call: process not found, second call: found
        mock_proc = Mock()
        mock_proc.info = {'name': 'TargetApplication.exe', 'pid': 1234}
        
        call_count = 0
        def iter_side_effect():
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return []
            return [mock_proc]
        
        mock_iter.side_effect = iter_side_effect
        
        with patch('time.sleep'):  # Speed up test
            result = wait_for_process("TargetApplication.exe", timeout=10, check_interval=0.1)
        
        assert result is True
    
    @patch('psutil.process_iter')
    def test_wait_for_process_timeout(self, mock_iter):
        """Test waiting for process with timeout"""
        from src.utils.process_monitor import wait_for_process
        
        mock_iter.return_value = []  # Process never found
        
        with patch('time.sleep'):  # Speed up test
            result = wait_for_process("TargetApplication.exe", timeout=0.1, check_interval=0.01)
        
        assert result is False


class TestMemoryManager:
    """Tests for memory management utilities"""
    
    def test_cleanup_memory(self):
        """Test memory cleanup"""
        from src.utils.memory_manager import cleanup_memory
        
        # Should not raise exception
        cleanup_memory()
        cleanup_memory(force=True)
    
    @patch('psutil.Process')
    def test_get_memory_usage(self, mock_process_class):
        """Test getting memory usage statistics"""
        from src.utils.memory_manager import get_memory_usage
        
        mock_process = Mock()
        mock_memory = Mock()
        mock_memory.rss = 200 * 1024 * 1024  # 200 MB
        mock_memory.vms = 300 * 1024 * 1024  # 300 MB
        mock_process.memory_info.return_value = mock_memory
        mock_process.memory_percent.return_value = 15.5
        mock_process_class.return_value = mock_process
        
        result = get_memory_usage()
        
        assert result['rss'] == 200.0
        assert result['vms'] == 300.0
        assert result['percent'] == 15.5
    
    @patch('src.utils.memory_manager.get_memory_usage')
    @patch('src.utils.memory_manager.cleanup_memory')
    def test_log_memory_usage(self, mock_cleanup, mock_get_usage):
        """Test logging memory usage"""
        from src.utils.memory_manager import log_memory_usage
        
        mock_get_usage.return_value = {'rss': 500.0, 'percent': 20.0}
        
        log_memory_usage(threshold_mb=800.0)
        
        mock_get_usage.assert_called_once()
        # Should not cleanup if below threshold
        mock_cleanup.assert_not_called()
    
    @patch('src.utils.memory_manager.get_memory_usage')
    @patch('src.utils.memory_manager.cleanup_memory')
    def test_optimize_memory_above_threshold(self, mock_cleanup, mock_get_usage):
        """Test memory optimization when above threshold"""
        from src.utils.memory_manager import optimize_memory
        
        mock_get_usage.side_effect = [
            {'rss': 900.0},  # Above threshold
            {'rss': 600.0}   # After cleanup
        ]
        
        result = optimize_memory(threshold_mb=800.0)
        
        assert result is True
        mock_cleanup.assert_called_once_with(force=True)
    
    @patch('src.utils.memory_manager.get_memory_usage')
    def test_optimize_memory_below_threshold(self, mock_get_usage):
        """Test memory optimization when below threshold"""
        from src.utils.memory_manager import optimize_memory
        
        mock_get_usage.return_value = {'rss': 500.0}
        
        result = optimize_memory(threshold_mb=800.0)
        
        assert result is False


class TestErrorHandler:
    """Tests for error handling utilities"""
    
    def test_retry_on_exception_success(self):
        """Test retry decorator with successful call"""
        from src.utils.error_handler import retry_on_exception
        
        @retry_on_exception(max_attempts=3)
        def successful_function():
            return "success"
        
        result = successful_function()
        assert result == "success"
    
    def test_retry_on_exception_retries(self):
        """Test retry decorator with retries"""
        from src.utils.error_handler import retry_on_exception
        
        call_count = 0
        
        @retry_on_exception(max_attempts=3, delay=0.01)
        def failing_then_success():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ValueError("Temporary error")
            return "success"
        
        with patch('time.sleep'):  # Speed up test
            result = failing_then_success()
        
        assert result == "success"
        assert call_count == 2
    
    def test_retry_on_exception_max_attempts(self):
        """Test retry decorator reaching max attempts"""
        from src.utils.error_handler import retry_on_exception
        
        @retry_on_exception(max_attempts=3, delay=0.01)
        def always_fails():
            raise ValueError("Always fails")
        
        with patch('time.sleep'):  # Speed up test
            with pytest.raises(ValueError):
                always_fails()
    
    def test_safe_execute_success(self):
        """Test safe execute with successful function"""
        from src.utils.error_handler import safe_execute
        
        def test_func():
            return "result"
        
        result = safe_execute(test_func)
        assert result == "result"
    
    def test_safe_execute_exception(self):
        """Test safe execute with exception"""
        from src.utils.error_handler import safe_execute
        
        def failing_func():
            raise ValueError("Error")
        
        result = safe_execute(failing_func, default_return="default")
        assert result == "default"
    
    def test_error_recovery_context_manager(self):
        """Test error recovery context manager"""
        from src.utils.error_handler import ErrorRecovery
        
        with ErrorRecovery(max_retries=3, delay=0.01) as recovery:
            # Should not raise if no error
            pass
        
        # Test with error
        with patch('time.sleep'):  # Speed up test
            with ErrorRecovery(max_retries=2, delay=0.01) as recovery:
                raise ValueError("Test error")


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

