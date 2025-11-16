"""
REST API endpoints
API routes for task management and statistics
"""

from flask import jsonify, request
from typing import Dict, List, Any
import logging
from ..database.task_repository import task_manager as global_task_manager

logger = logging.getLogger(__name__)

def register_api_routes(app):
    """Register API routes with Flask app"""
    
    @app.route('/api/tasks')
    def api_tasks():
        """API endpoint for all tasks data"""
        task_manager = global_task_manager
        if not task_manager:
            return jsonify({'error': 'Database not initialized'}), 500
        
        try:
            tasks = task_manager.get_all_tasks()
            return jsonify(tasks)
        except Exception as e:
            logger.error(f"Error fetching tasks: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/task/<int:task_id>')
    def api_task_by_id(task_id):
        """API endpoint for specific task by ID"""
        task_manager = global_task_manager
        if not task_manager:
            return jsonify({'error': 'Database not initialized'}), 500
        
        try:
            task = task_manager.get_task_by_id(task_id)
            if task:
                return jsonify(task)
            else:
                return jsonify({'error': 'Task not found'}), 404
        except Exception as e:
            logger.error(f"Error fetching task: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/stats')
    def api_stats():
        """API endpoint for statistics"""
        task_manager = global_task_manager
        if not task_manager:
            return jsonify({'error': 'Database not initialized'}), 500
        
        try:
            stats = task_manager.get_statistics()
            return jsonify(stats)
        except Exception as e:
            logger.error(f"Error fetching statistics: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/search_tasks')
    def api_search_tasks():
        """API endpoint for task search"""
        task_manager = global_task_manager
        if not task_manager:
            return jsonify({'error': 'Database not initialized'}), 500
        
        try:
            search_term = request.args.get('q', '').strip()
            if not search_term:
                return jsonify([])
            
            results = task_manager.search_tasks(search_term)
            return jsonify(results)
        except Exception as e:
            logger.error(f"Error searching tasks: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/nodes')
    def api_nodes():
        """API endpoint for worker nodes"""
        task_manager = global_task_manager
        if not task_manager:
            return jsonify({'error': 'Database not initialized'}), 500
        
        try:
            nodes = task_manager.get_all_nodes()
            return jsonify(nodes)
        except Exception as e:
            logger.error(f"Error fetching nodes: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/task/<int:task_id>/progress', methods=['POST'])
    def api_update_progress(task_id):
        """API endpoint to update task progress"""
        task_manager = global_task_manager
        if not task_manager:
            return jsonify({'error': 'Database not initialized'}), 500
        
        try:
            data = request.get_json()
            progress = data.get('progress')
            
            if progress is None:
                return jsonify({'error': 'Progress value required'}), 400
            
            success = task_manager.update_task_progress(task_id, progress)
            if success:
                return jsonify({'success': True, 'message': f'Progress updated to {progress}%'})
            else:
                return jsonify({'error': 'Failed to update progress'}), 500
        except Exception as e:
            logger.error(f"Error updating progress: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/task/<int:task_id>/complete', methods=['POST'])
    def api_mark_completed(task_id):
        """API endpoint to mark task as completed"""
        task_manager = global_task_manager
        if not task_manager:
            return jsonify({'error': 'Database not initialized'}), 500
        
        try:
            data = request.get_json() or {}
            metadata = data.get('metadata')
            
            success = task_manager.mark_task_completed(task_id, metadata)
            if success:
                return jsonify({'success': True, 'message': 'Task marked as completed'})
            else:
                return jsonify({'error': 'Failed to mark task as completed'}), 500
        except Exception as e:
            logger.error(f"Error marking task as completed: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/task/<int:task_id>/release', methods=['POST'])
    def api_release_task(task_id):
        """API endpoint to release a task"""
        task_manager = global_task_manager
        if not task_manager:
            return jsonify({'error': 'Database not initialized'}), 500
        
        try:
            success = task_manager.release_task(task_id)
            if success:
                return jsonify({'success': True, 'message': 'Task released'})
            else:
                return jsonify({'error': 'Failed to release task'}), 500
        except Exception as e:
            logger.error(f"Error releasing task: {e}")
            return jsonify({'error': str(e)}), 500
