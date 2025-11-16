"""
Database package for Computer Vision Automation Framework
"""

from .connection_pool import DatabaseManager
from .task_repository import TaskManager, initialize
from .config import DB_CONFIG, APP_CONFIG, LOGGING_CONFIG

# Initialize database managers
db_manager, task_manager = initialize()

__all__ = [
    'db_manager',
    'task_manager',
    'DatabaseManager',
    'TaskManager',
    'DB_CONFIG',
    'APP_CONFIG',
    'LOGGING_CONFIG',
    'initialize'
]
