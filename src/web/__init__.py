"""
Web dashboard module
Flask-based monitoring and management interface
"""

from .app import app, init_app
from .api import register_api_routes

__all__ = ['app', 'init_app', 'register_api_routes']
