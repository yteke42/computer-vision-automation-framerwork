# Computer Vision Automation Framework - Documentation

## Overview

A distributed automation system built with OpenCV template matching, OCR-based state detection, and PostgreSQL for concurrent task management across multiple nodes. The framework supports real-time monitoring over a LAN connection and includes error-recovery mechanisms designed for long-running automation workflows.

## Documentation

- `architecture.md` - System architecture overview
- `api_reference.md` - API documentation
- `state_machine.md` - State machine documentation
- `deployment.md` - Deployment guide

## About This Project

I originally built this system as a fully automated computer vision controller for a game, where multiple machines could run the application autonomously while I monitored their progress through a web dashboard.

Since I cannot publish that original version, I created this sanitized and shareable framework that contains the same architecture, but is fully generic and configurable for any desktop application.

This version provides all the core functionality—state detection, workflow automation, distributed task assignment, and a monitoring dashboard—while allowing you to define your own custom automation logic.

## How to Use

You can adapt this framework to almost any application by writing your own automation workflow inside the `automation/` directory.

Some components may require light customization (e.g., your own templates, states, actions), but the overall structure works for general automation scenarios.

### Key Components

1. **State Machine** (`src/core/state_machine.py`): Define your workflow states and transitions
2. **Template Matching** (`src/vision/template_matcher.py`): Add your UI template images to `templates/` folder
3. **Automation Logic** (`src/automation/`): Customize UI interactions for your application
4. **Task Management** (`src/database/task_repository.py`): Tasks are managed through the database

### Example Workflow

1. Add tasks to the database using the web dashboard or API
2. Worker nodes automatically pick up available tasks
3. State machine executes the automation workflow
4. Progress is tracked and updated in real-time
5. Completed tasks are marked and available for post-processing

## Database Setup

This framework uses PostgreSQL for task management, concurrency control, and distributed execution.

### Recommended Setup

1. **Install PostgreSQL**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install postgresql postgresql-contrib
   
   # macOS
   brew install postgresql
   
   # Windows
   # Download from https://www.postgresql.org/download/windows/
   ```

2. **Create Database**
   ```sql
   CREATE DATABASE automation_framework;
   ```

3. **Run Schema**
   ```bash
   psql -U postgres -d automation_framework -f src/database/schema.sql
   ```

4. **Configure Environment**
   
   Create an `.env` file in the project root:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=automation_framework
   DB_USER=postgres
   DB_PASSWORD=your_password_here
   ```

## Getting Started

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Up Database**
   - Follow the database setup steps above
   - Update `.env` with your database credentials

3. **Add Templates**
   - Place your UI template images in `templates/` folder
   - Templates should be PNG format with transparent backgrounds

4. **Run Examples**
   ```bash
   # Basic automation example
   python examples/basic_automation.py
   
   # Screen-based automation
   python examples/screen_based_automation.py
   
   # Complete workflow
   python examples/complete_workflow_example.py
   ```

5. **Start Worker Node**
   ```bash
   # Workers run Python scripts directly - no executables needed
   python examples/worker_node_example.py --mode loop
   ```
   
   **Note:** Workers run Python scripts directly. Each worker machine needs:
   - Python 3.8+ and dependencies installed
   - Project code (cloned or copied)
   - Database network access
   - Templates folder with UI images
   
   See [Deployment Guide](deployment.md) for detailed worker setup instructions.

6. **Start Web Dashboard**
   ```bash
   python examples/web_dashboard_example.py
   ```

## Customization

### Adding Custom States

Edit `src/core/state_machine.py` to add your own workflow states:

```python
def handle_custom_state():
    """Handle your custom state"""
    # Your automation logic here
    pass
```

### Adding Templates

1. Take screenshots of UI elements you want to detect
2. Save as PNG files in `templates/` folder
3. Use in your automation code:
   ```python
   from src.vision import template_matcher
   position = template_matcher.find_template_position("your_template.png")
   ```

### Customizing Automation

Edit files in `src/automation/` to customize:
- UI interactions (`ui_interaction.py`)
- Window management (`window_manager.py`)
- Session handling (`session_manager.py`)
- Form filling (`form_handler.py`)

## Architecture Highlights

- **Distributed Task Distribution**: Uses PostgreSQL `SELECT FOR UPDATE SKIP LOCKED` for conflict-free task assignment
- **Connection Pooling**: Efficient database connection management for concurrent operations
- **State Machine Pattern**: Clean separation of workflow states and transitions
- **Modular Design**: Each component is independent and easily testable
- **Error Recovery**: Automatic retry mechanisms and error handling

## Performance Considerations

- **Template Matching**: Optimized with OpenCV's efficient template matching algorithms
- **OCR Processing**: Configurable preprocessing for better accuracy
- **Database Queries**: Indexed queries for fast task retrieval
- **Memory Management**: Automatic cleanup and memory monitoring

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Verify PostgreSQL is running
   - Check `.env` configuration
   - Ensure database exists and schema is created

2. **Template Matching Not Working**
   - Verify template images exist
   - Check screen resolution matches template resolution
   - Adjust threshold if needed

3. **OCR Errors**
   - Install Tesseract OCR
   - Set `TESSERACT_CMD` in `.env` if needed
   - Check image quality and region coordinates

4. **Automation Not Working**
   - Verify target application is running
   - Check window titles match configuration
   - Ensure proper permissions for UI automation
