"""
Pytest configuration and fixtures
Shared fixtures for all tests
"""

import pytest
import numpy as np
import tempfile
import shutil
from pathlib import Path


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests"""
    temp_path = tempfile.mkdtemp()
    yield Path(temp_path)
    shutil.rmtree(temp_path)


@pytest.fixture
def sample_image():
    """Create a sample image for testing"""
    return np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)


@pytest.fixture
def sample_grayscale_image():
    """Create a sample grayscale image for testing"""
    return np.random.randint(0, 255, (100, 100), dtype=np.uint8)


@pytest.fixture
def mock_database_connection():
    """Create a mock database connection"""
    from unittest.mock import Mock
    
    mock_conn = Mock()
    mock_cursor = Mock()
    mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
    mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)
    mock_conn.commit = Mock()
    mock_conn.rollback = Mock()
    
    return mock_conn, mock_cursor


@pytest.fixture
def mock_db_manager():
    """Create a mock database manager"""
    from unittest.mock import Mock
    
    mock_manager = Mock()
    mock_conn = Mock()
    mock_cursor = Mock()
    
    mock_manager.get_connection.return_value = mock_conn
    mock_manager.return_connection = Mock()
    mock_conn.cursor.return_value.__enter__ = Mock(return_value=mock_cursor)
    mock_conn.cursor.return_value.__exit__ = Mock(return_value=None)
    mock_conn.commit = Mock()
    mock_conn.rollback = Mock()
    
    return mock_manager, mock_conn, mock_cursor

