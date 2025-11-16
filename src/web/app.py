"""
Flask web application
Real-time monitoring dashboard for task management
"""

from flask import Flask, render_template_string, jsonify, request, redirect, url_for
import os
from dotenv import load_dotenv
import logging

from ..database import initialize, task_manager as global_task_manager

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Initialize database managers
db_manager = None
task_manager = None

def init_app():
    """Initialize the Flask app with database connections"""
    global db_manager, task_manager
    db_manager, task_manager = initialize()
    # Also register API routes
    from .api import register_api_routes
    register_api_routes(app)
    return app

# HTML template for main dashboard
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Task Monitor</title>
    <style>
        :root {
            --bg-primary: #ffffff;
            --bg-secondary: #f8f9fa;
            --bg-tertiary: #e9ecef;
            --text-primary: #333333;
            --text-secondary: #666666;
            --border-color: #ddd;
            --header-bg: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --card-shadow: 0 2px 10px rgba(0,0,0,0.1);
            --container-shadow: 0 10px 30px rgba(0,0,0,0.2);
            --success-bg: #d4edda;
            --success-color: #155724;
            --error-bg: #f8d7da;
            --error-color: #721c24;
            --warning-bg: #fff3cd;
            --warning-color: #856404;
        }

        [data-theme="dark"] {
            --bg-primary: #1a1a1a;
            --bg-secondary: #2d2d2d;
            --bg-tertiary: #404040;
            --text-primary: #ffffff;
            --text-secondary: #cccccc;
            --border-color: #555555;
            --header-bg: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            --card-shadow: 0 2px 10px rgba(0,0,0,0.3);
            --container-shadow: 0 10px 30px rgba(0,0,0,0.5);
            --success-bg: #1e4d2b;
            --success-color: #4ade80;
            --error-bg: #4d1e1e;
            --error-color: #f87171;
            --warning-bg: #4d3e1e;
            --warning-color: #fbbf24;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: var(--header-bg);
            min-height: 100vh;
            color: var(--text-primary);
            transition: all 0.3s ease;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: var(--bg-primary);
            border-radius: 15px;
            box-shadow: var(--container-shadow);
            overflow: hidden;
            transition: all 0.3s ease;
        }
        .header {
            background: var(--header-bg);
            color: white;
            padding: 20px;
            text-align: center;
            position: relative;
        }
        .theme-toggle {
            position: absolute;
            top: 20px;
            right: 20px;
            background: rgba(255, 255, 255, 0.2);
            border: none;
            color: white;
            padding: 8px 12px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.3s ease;
        }
        .theme-toggle:hover {
            background: rgba(255, 255, 255, 0.3);
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 20px;
            background: var(--bg-secondary);
            transition: all 0.3s ease;
        }
        .stat-card {
            background: var(--bg-primary);
            padding: 20px;
            border-radius: 10px;
            box-shadow: var(--card-shadow);
            text-align: center;
            transition: all 0.3s ease;
        }
        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }
        .stat-label {
            color: var(--text-secondary);
            margin-top: 5px;
        }
        .add-task-section {
            background: var(--bg-secondary);
            padding: 20px;
            border-radius: 10px;
            margin: 20px;
            transition: all 0.3s ease;
        }
        .form-group {
            margin-bottom: 15px;
        }
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: var(--text-primary);
        }
        .form-group input, .form-group textarea {
            width: 97%;
            padding: 10px;
            border: 1px solid var(--border-color);
            border-radius: 5px;
            font-size: 14px;
            background: var(--bg-primary);
            color: var(--text-primary);
            transition: all 0.3s ease;
        }
        .form-group input:focus, .form-group textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
        }
        .submit-btn {
            background: #28a745;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        .submit-btn:hover {
            background: #218838;
        }
        .message {
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
        }
        .message.success {
            background: var(--success-bg);
            color: var(--success-color);
            border: 1px solid var(--success-color);
        }
        .message.error {
            background: var(--error-bg);
            color: var(--error-color);
            border: 1px solid var(--error-color);
        }
        .tasks-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        .tasks-table th,
        .tasks-table td {
            padding: 12px 8px;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
            transition: all 0.3s ease;
        }
        .tasks-table th {
            background: var(--bg-secondary);
            font-weight: bold;
            color: var(--text-primary);
        }
        .tasks-table td {
            color: var(--text-primary);
        }
        .progress-100 {
            background: var(--success-bg) !important;
            color: var(--success-color) !important;
        }
        .running {
            background: var(--warning-bg);
            color: var(--warning-color);
        }
        .refresh-btn {
            background: #667eea;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            margin: 10px;
        }
        .refresh-btn:hover {
            background: #5a6fd8;
        }
        .status-indicator {
            display: inline-block;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            margin-right: 5px;
        }
        .status-running { background: #ffc107; }
        .status-pending { background: #6c757d; }
        .status-completed { background: #28a745; }
        .action-btn {
            padding: 5px 10px;
            border: none;
            border-radius: 3px;
            cursor: pointer;
            font-size: 12px;
            margin: 2px;
        }
        .edit-btn {
            background: #007bff;
            color: white;
        }
        .edit-btn:hover {
            background: #0056b3;
        }
        .delete-btn {
            background: #dc3545;
            color: white;
        }
        .delete-btn:hover {
            background: #c82333;
        }
        .edit-form {
            display: none;
            background: var(--bg-secondary);
            padding: 10px;
            border-radius: 5px;
            margin: 5px 0;
        }
        .edit-form input, .edit-form select, .edit-form textarea {
            padding: 5px;
            margin: 2px;
            border: 1px solid var(--border-color);
            border-radius: 3px;
            background: var(--bg-primary);
            color: var(--text-primary);
        }
        .save-all-btn {
            background: #28a745;
            color: white;
            padding: 4px 12px;
            border-radius: 3px;
            cursor: pointer;
            font-size: 12px;
            margin-right: 5px;
            font-weight: bold;
        }
        .cancel-btn {
            background: #6c757d;
            color: white;
        }
        .modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.5);
        }
        .modal-content {
            background-color: var(--bg-primary);
            margin: 15% auto;
            padding: 20px;
            border-radius: 10px;
            width: 80%;
            max-width: 500px;
            position: relative;
            color: var(--text-primary);
            transition: all 0.3s ease;
        }
        .close {
            color: #aaa;
            float: right;
            font-size: 28px;
            font-weight: bold;
            cursor: pointer;
        }
        .close:hover {
            color: var(--text-primary);
        }
        .task-info {
            font-family: monospace;
            background: var(--bg-secondary);
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
            white-space: pre-line;
            color: var(--text-primary);
        }
        .search-container {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            align-items: center;
            flex-wrap: wrap;
        }
        .search-input {
            padding: 10px;
            border: 1px solid var(--border-color);
            border-radius: 5px;
            background: var(--bg-primary);
            color: var(--text-primary);
            min-width: 300px;
            font-size: 14px;
        }
        .search-input:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
        }
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        @keyframes slideOut {
            from {
                transform: translateX(0);
                opacity: 1;
            }
            to {
                transform: translateX(100%);
                opacity: 0;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <button class="theme-toggle" onclick="toggleTheme()" id="themeToggle">🌙 Dark</button>
            <h1>📊 Task Monitor</h1>
            <p>Real-time task management dashboard</p>
            <button class="refresh-btn" onclick="window.location.reload()">🔄 Refresh</button>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{{ stats.total_tasks }}</div>
                <div class="stat-label">Total Tasks</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.completed_tasks }}</div>
                <div class="stat-label">Completed</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.running_tasks }}</div>
                <div class="stat-label">Currently Running</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.pending_tasks }}</div>
                <div class="stat-label">Pending</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.post_processing_ready }}</div>
                <div class="stat-label">Ready for Post-Processing</div>
            </div>
        </div>
        
        <div class="add-task-section">
            <h2>➕ Add New Task</h2>
            {% if message %}
            <div class="message {{ 'success' if success else 'error' }}">
                {{ message }}
            </div>
            {% endif %}
            <form method="POST" action="/add_task">
                <div class="form-group">
                    <label for="name">Task Name:</label>
                    <input type="text" id="name" name="name" placeholder="e.g., Task-001" required>
                </div>
                <div class="form-group">
                    <label for="credentials">Credentials:</label>
                    <input type="text" id="credentials" name="credentials" placeholder="Username:Password or API key" required>
                </div>
                <div class="form-group">
                    <label for="notes">Notes (optional):</label>
                    <textarea id="notes" name="notes" rows="3" placeholder="Additional information about this task"></textarea>
                </div>
                <button type="submit" class="submit-btn">➕ Add Task</button>
            </form>
        </div>
        
        <div style="padding: 20px;">
            <h2>📋 Task Details</h2>
            <div class="search-container">
                <input type="text" id="searchInput" class="search-input" placeholder="Search tasks by name or metadata...">
                <button class="refresh-btn" onclick="searchTasks()">🔍 Search</button>
                <button class="refresh-btn" onclick="clearSearch()">❌ Clear</button>
            </div>
            
            {% if search_results %}
            <div class="search-results">
                <h3>🔍 Search Results for "{{ search_term }}"</h3>
                <div style="display: grid; gap: 10px;">
                    {% for task in search_results %}
                    <div class="search-result-item">
                        <div style="font-weight: bold; color: var(--text-primary); margin-bottom: 5px;">
                            {{ task.name }} - Progress: {{ task.progress }}%
                            {% if task.is_completed %}<span style="color: #28a745; margin-left: 10px;">[COMPLETED]</span>{% endif %}
                        </div>
                        <div style="color: var(--text-secondary);">
                            Status: {{ task.status }} | Node: {{ task.node_name or 'None' }}
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}
            
            <table class="tasks-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Progress</th>
                        <th>Status</th>
                        <th>Node</th>
                        <th>Post-Processed</th>
                        <th>Completed</th>
                        <th>Created</th>
                        <th>Updated</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {% for task in tasks %}
                    <tr class="
                        {% if task.progress == 100 %}progress-100{% endif %}
                        {% if task.is_running %}running{% endif %}
                    ">
                        <td>{{ task.id }}</td>
                        <td>{{ task.name }}</td>
                        <td>{{ task.progress }}%</td>
                        <td>
                            <span class="status-indicator 
                                {% if task.is_running %}status-running{% elif task.progress == 100 %}status-completed{% else %}status-pending{% endif %}">
                            </span>
                            {{ task.status }}
                        </td>
                        <td>{{ task.node_name or 'None' }}</td>
                        <td>{% if task.is_post_processed %}✅{% else %}❌{% endif %}</td>
                        <td>{% if task.is_completed %}✅{% else %}❌{% endif %}</td>
                        <td>{{ task.created_at.strftime('%Y-%m-%d %H:%M') if task.created_at else 'N/A' }}</td>
                        <td>{{ task.updated_at.strftime('%Y-%m-%d %H:%M') if task.updated_at else 'N/A' }}</td>
                        <td>
                            <button class="action-btn edit-btn" onclick="editTask({{ task.id }})">Edit</button>
                            <button class="action-btn delete-btn" onclick="confirmDelete({{ task.id }})">Delete</button>
                            <button class="action-btn info-btn" onclick="viewTaskInfo({{ task.id }})">View Info</button>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
    
    <div id="taskInfoModal" class="modal">
        <div class="modal-content">
            <span class="close" onclick="closeModal()">&times;</span>
            <h2>Task Details</h2>
            <div class="task-info" id="taskInfoContent">
                Loading...
            </div>
        </div>
    </div>

    <script>
        // Theme management
        function initTheme() {
            const savedTheme = localStorage.getItem('theme') || 'light';
            document.documentElement.setAttribute('data-theme', savedTheme);
            updateThemeButton(savedTheme);
        }

        function toggleTheme() {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeButton(newTheme);
        }

        function updateThemeButton(theme) {
            const button = document.getElementById('themeToggle');
            if (theme === 'dark') {
                button.textContent = '☀️ Light';
            } else {
                button.textContent = '🌙 Dark';
            }
        }

        initTheme();

        // Auto-refresh every 5 minutes
        setTimeout(function() {
            location.reload();
        }, 300000);
        
        // Edit task function
        function editTask(taskId) {
            const row = event.target.closest('tr');
            const progressCell = row.cells[2];
            const statusCell = row.cells[3];
            const notesCell = row.cells[9];
            const actionsCell = row.cells[9];
            
            // Create edit form for progress
            progressCell.innerHTML = `
                <input type="number" min="0" max="100" value="${progressCell.textContent.replace('%', '')}" id="progress-${taskId}" style="width: 60px;">
            `;
            
            // Create edit form for status
            const statusValue = statusCell.textContent.trim().replace(/[^\w\s]/g, '').trim();
            statusCell.innerHTML = `
                <select id="status-${taskId}">
                    <option value="pending" ${statusValue === 'pending' ? 'selected' : ''}>Pending</option>
                    <option value="running" ${statusValue === 'running' ? 'selected' : ''}>Running</option>
                    <option value="completed" ${statusValue === 'completed' ? 'selected' : ''}>Completed</option>
                    <option value="failed" ${statusValue === 'failed' ? 'selected' : ''}>Failed</option>
                </select>
            `;
            
            // Replace action buttons with save/cancel buttons
            actionsCell.innerHTML = `
                <button class="action-btn save-all-btn" onclick="saveAllChanges(${taskId})">Save All</button>
                <button class="action-btn cancel-btn" onclick="cancelEdit(${taskId})">Cancel</button>
            `;
        }
        
        function saveAllChanges(taskId) {
            const updates = {};
            
            const progressValue = document.getElementById(`progress-${taskId}`).value;
            if (progressValue !== '') {
                updates.progress = progressValue;
            }
            
            const statusValue = document.getElementById(`status-${taskId}`).value;
            updates.status = statusValue;
            
            const formData = new FormData();
            for (const [field, value] of Object.entries(updates)) {
                formData.append(field, value);
            }
            
            fetch(`/update_task_multiple/${taskId}`, {
                method: 'POST',
                body: formData
            }).then(response => response.json())
            .then(data => {
                if (data.success) {
                    showMessage(data.message, 'success');
                    setTimeout(() => {
                        location.reload();
                    }, 1000);
                } else {
                    showMessage(data.message, 'error');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showMessage('An error occurred while updating task', 'error');
            });
        }
        
        function cancelEdit(taskId) {
            location.reload();
        }
        
        function confirmDelete(taskId) {
            fetch(`/api/task/${taskId}`)
                .then(response => response.json())
                .then(task => {
                    if (task) {
                        if (confirm(`Are you sure you want to delete task "${task.name}"?`)) {
                            const formData = new FormData();
                            fetch(`/delete_task/${taskId}`, {
                                method: 'POST',
                                body: formData
                            }).then(response => {
                                if (response.redirected) {
                                    window.location.href = response.url;
                                }
                            });
                        }
                    } else {
                        alert('Task not found!');
                    }
                })
                .catch(error => {
                    console.error('Error fetching task info:', error);
                    alert('Error loading task information!');
                });
        }
        
        function viewTaskInfo(taskId) {
            fetch(`/api/task/${taskId}`)
                .then(response => response.json())
                .then(task => {
                    if (task) {
                        const infoText = `Name: ${task.name || 'N/A'}\\nProgress: ${task.progress}%\\nStatus: ${task.status}\\nNode: ${task.node_name || 'None'}\\nCreated: ${formatDate(task.created_at)}\\nUpdated: ${formatDate(task.updated_at)}\\nNotes: ${task.notes || 'None'}\\nMetadata: ${JSON.stringify(task.metadata, null, 2)}`;
                        document.getElementById('taskInfoContent').textContent = infoText;
                        document.getElementById('taskInfoModal').style.display = 'block';
                    } else {
                        alert('Task not found!');
                    }
                })
                .catch(error => {
                    console.error('Error fetching task info:', error);
                    alert('Error loading task information!');
                });
        }
        
        function closeModal() {
            document.getElementById('taskInfoModal').style.display = 'none';
        }
        
        function formatDate(dateString) {
            if (!dateString) return 'N/A';
            const date = new Date(dateString);
            return date.toLocaleString();
        }
        
        window.onclick = function(event) {
            const modal = document.getElementById('taskInfoModal');
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        }
        
        function showMessage(message, type) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            messageDiv.textContent = message;
            messageDiv.style.position = 'fixed';
            messageDiv.style.top = '20px';
            messageDiv.style.right = '20px';
            messageDiv.style.zIndex = '9999';
            messageDiv.style.padding = '10px 20px';
            messageDiv.style.borderRadius = '5px';
            messageDiv.style.animation = 'slideIn 0.3s ease-out';
            
            document.body.appendChild(messageDiv);
            
            setTimeout(() => {
                messageDiv.style.animation = 'slideOut 0.3s ease-out';
                setTimeout(() => {
                    if (messageDiv.parentNode) {
                        messageDiv.parentNode.removeChild(messageDiv);
                    }
                }, 300);
            }, 3000);
        }
        
        function searchTasks() {
            const searchTerm = document.getElementById('searchInput').value.trim();
            if (searchTerm) {
                window.location.href = `/search_tasks?q=${encodeURIComponent(searchTerm)}`;
            }
        }
        
        function clearSearch() {
            window.location.href = '/';
        }
        
        document.getElementById('searchInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                searchTasks();
            }
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Main page"""
    global task_manager
    if not task_manager:
        task_manager = global_task_manager
    if not task_manager:
        return "Database not initialized. Please check configuration.", 500
    
    tasks = task_manager.get_all_tasks()
    stats = task_manager.get_statistics()
    
    success = request.args.get('success') == 'true'
    message = request.args.get('message', '')
    
    return render_template_string(HTML_TEMPLATE, 
                               tasks=tasks, 
                               stats=stats,
                               success=success,
                               message=message,
                               search_results=None,
                               search_term='')

@app.route('/add_task', methods=['POST'])
def add_task():
    """Add new task"""
    if not task_manager:
        return "Database not initialized.", 500
    
    name = request.form.get('name', '').strip()
    credentials = request.form.get('credentials', '').strip()
    notes = request.form.get('notes', '').strip()
    
    if not name or not credentials:
        tasks = task_manager.get_all_tasks()
        stats = task_manager.get_statistics()
        return render_template_string(HTML_TEMPLATE, 
                                   tasks=tasks, 
                                   stats=stats,
                                   success=False,
                                   message="Name and credentials are required!",
                                   search_results=None,
                                   search_term='')
    
    success, message = task_manager.add_task(name, credentials, notes=notes if notes else None)
    
    if success:
        return redirect(url_for('index', success='true', message=message))
    else:
        tasks = task_manager.get_all_tasks()
        stats = task_manager.get_statistics()
        return render_template_string(HTML_TEMPLATE, 
                                   tasks=tasks, 
                                   stats=stats,
                                   success=False,
                                   message=message,
                                   search_results=None,
                                   search_term='')

@app.route('/delete_task/<int:task_id>', methods=['POST'])
def delete_task_route(task_id):
    """Delete task route"""
    if not task_manager:
        return "Database not initialized.", 500
    
    success, message = task_manager.delete_task(task_id)
    if success:
        return redirect(url_for('index', success='true', message=message))
    else:
        return redirect(url_for('index', success='false', message=message))

@app.route('/update_task/<int:task_id>', methods=['POST'])
def update_task_route(task_id):
    """Update task field route"""
    if not task_manager:
        return "Database not initialized.", 500
    
    field = request.form.get('field')
    value = request.form.get('value', '').strip()
    
    if not field or value == '':
        return redirect(url_for('index', success='false', message="Field and value are required!"))
    
    success, message = task_manager.update_task_field(task_id, field, value)
    if success:
        return redirect(url_for('index', success='true', message=message))
    else:
        return redirect(url_for('index', success='false', message=message))

@app.route('/update_task_multiple/<int:task_id>', methods=['POST'])
def update_task_multiple_fields_route(task_id):
    """Update multiple fields of a task at once"""
    if not task_manager:
        return jsonify({'success': False, 'message': 'Database not initialized'}), 500
    
    updates = request.form.to_dict()
    
    if not updates:
        return jsonify({'success': False, 'message': "No fields to update!"})
    
    success, message = task_manager.update_task_multiple_fields(task_id, updates)
    return jsonify({'success': success, 'message': message})

@app.route('/search_tasks')
def search_tasks_route():
    """Search for tasks route"""
    if not task_manager:
        return "Database not initialized.", 500
    
    search_term = request.args.get('q', '').strip()
    
    if not search_term:
        return redirect(url_for('index'))
    
    results = task_manager.search_tasks(search_term)
    stats = task_manager.get_statistics()
    
    return render_template_string(HTML_TEMPLATE, 
                               tasks=task_manager.get_all_tasks(), 
                               stats=stats,
                               search_results=results,
                               search_term=search_term)

if __name__ == '__main__':
    init_app()
    host = os.getenv('WEB_HOST', '0.0.0.0')
    port = int(os.getenv('WEB_PORT', '5000'))
    
    print("🌐 Starting web monitor...")
    print(f"📱 Access from other computers: http://{host}:{port}")
    print(f"💻 Local access: http://localhost:{port}")
    print("⏹️  Press Ctrl+C to stop")
    
    app.run(host=host, port=port, debug=False)
