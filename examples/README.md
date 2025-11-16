# Examples

This directory contains example scripts demonstrating how to use the Computer Vision Automation Framework.

## Examples Overview

### 1. `basic_automation.py`
Basic automation examples showing:
- Adding tasks to the database
- Retrieving tasks
- Updating task progress
- Running the automation loop

**Usage:**
```bash
python examples/basic_automation.py
```

### 2. `web_dashboard_example.py`
Example of running the web monitoring dashboard.

**Usage:**
```bash
python examples/web_dashboard_example.py
```

The dashboard will be accessible at:
- Local: http://localhost:5000
- Network: http://<your-ip>:5000

### 3. `vision_example.py`
Examples of using computer vision features:
- Screenshot capture
- Template matching
- OCR text extraction
- Image processing
- Pixel finding utilities

**Usage:**
```bash
python examples/vision_example.py
```

**Note:** Some examples require:
- Template images in `templates/` folder
- Application window visible on screen
- Proper screen resolution

### 4. `automation_example.py`
Examples of using UI automation features:
- UI interaction (clicks, keyboard)
- Window management
- Session management
- Popup handling
- Form handling

**Usage:**
```bash
python examples/automation_example.py
```

**Warning:** This example will interact with your system. Make sure you're ready before running.

### 5. `database_example.py`
Examples of database operations:
- Database connection
- Task CRUD operations
- Task distribution
- Post-processing

**Usage:**
```bash
python examples/database_example.py
```

**Requirements:**
- PostgreSQL database running
- Database configured in `.env` file
- Database schema created (see `src/database/schema.sql`)

### 6. `worker_node_example.py`
Example of setting up and running a worker node:
- Worker node registration
- Heartbeat mechanism
- Task processing loop
- Graceful shutdown

**Usage:**
```bash
# Simple mode (process one task)
python examples/worker_node_example.py --mode simple

# Loop mode (continuous processing)
python examples/worker_node_example.py --mode loop
```

**Note:** Workers run Python scripts directly - no executables or builds required. Each worker machine needs Python 3.8+, dependencies, and database access. See [Deployment Guide](../docs/deployment.md) for complete setup instructions.

### 7. `complete_workflow_example.py`
End-to-end example showing the complete automation workflow:
- Database initialization
- Task creation
- Worker node setup
- Task processing
- Progress monitoring
- Completion handling

**Usage:**
```bash
# Complete workflow
python examples/complete_workflow_example.py --mode complete

# Quick start (minimal setup)
python examples/complete_workflow_example.py --mode quick
```

### 8. `screen_based_automation.py`
**NEW!** Examples of automating tasks based on screen detection:
- Click when template appears
- Wait for text then take action
- Detect progress and continue
- Click when color detected
- Fill form when page loads
- Handle popups automatically
- Complete automated workflows
- Conditional automation
- Continuous monitoring

**Usage:**
```bash
python examples/screen_based_automation.py
```

This interactive example lets you choose which scenario to run, or run all examples.

**Key Features:**
- Template-based detection and clicking
- OCR-based text detection and actions
- Pixel color detection and automation
- Multi-step workflows
- Error handling and retries
- Real-world automation scenarios

## Prerequisites

Before running the examples, make sure:

1. **Database Setup:**
   - PostgreSQL is installed and running
   - Database is created
   - Schema is initialized (run `src/database/schema.sql`)
   - `.env` file is configured with database credentials

2. **Dependencies:**
   - All required packages are installed (`pip install -r requirements.txt`)
   - Tesseract OCR is installed (for OCR examples)

3. **Configuration:**
   - `.env` file exists with proper configuration
   - Template images are in `templates/` folder (if using template matching)
   - Application windows are available (if testing automation)

## Running Examples

### From Project Root

```bash
# Make sure you're in the project root directory
cd computer-vision-automation-framerwork

# Run an example
python examples/basic_automation.py
```

### From Examples Directory

```bash
# Navigate to examples directory
cd examples

# Run an example (adjust import paths if needed)
python basic_automation.py
```

## Screen-Based Automation

The `screen_based_automation.py` example demonstrates the most common automation pattern:
**Detect something on screen → Take action**

### Common Patterns:

1. **Wait and Click:**
   ```python
   # Wait for button to appear, then click it
   position = template_matcher.find_template_position("button.png", timeout=30)
   if position:
       ui_interaction.click_at_position(position[0], position[1])
   ```

2. **Text Detection:**
   ```python
   # Wait for text, then take action
   text = ocr_engine.read_text_from_region((x, y, width, height))
   if "Ready" in text:
       ui_interaction.click_at_position(click_x, click_y)
   ```

3. **Progress Monitoring:**
   ```python
   # Monitor progress and act when threshold reached
   progress = ocr_engine.extract_progress_from_region(region)
   if progress >= 50:
       ui_interaction.click_at_position(continue_x, continue_y)
   ```

4. **Color Detection:**
   ```python
   # Click when color changes (e.g., button turns green)
   color = pixel_finder.get_pixel_color(x, y)
   if pixel_finder.compare_pixel_colors(color, (0, 255, 0), tolerance=10):
       ui_interaction.click_at_position(x, y)
   ```

## Example Workflow

A typical workflow using the framework:

1. **Setup Database:**
   ```python
   from src.database import task_repository
   db_manager, task_manager = task_repository.initialize()
   ```

2. **Add Tasks:**
   ```python
   task_manager.add_task("Task-001", "credentials", "notes")
   ```

3. **Start Worker Node:**
   ```python
   from src.workers import WorkerNode
   worker = WorkerNode()
   worker.register_node()
   ```

4. **Process Tasks:**
   ```python
   from src.workers import execute_task_with_monitoring
   task = task_manager.get_next_task(node_name)
   execute_task_with_monitoring(task['id'], task['credentials'], task['progress'])
   ```

5. **Monitor Progress:**
   - Use web dashboard: `python examples/web_dashboard_example.py`
   - Or query database directly

## Customization

All examples can be customized for your specific use case:

- **Templates:** Place your template images in `templates/` folder
- **Configuration:** Modify `.env` file for your environment
- **Automation Logic:** Customize state machine in `src/core/state_machine.py`
- **UI Interactions:** Configure in `src/automation/ui_interaction.py`

## Troubleshooting

### Database Connection Errors
- Check PostgreSQL is running
- Verify `.env` configuration
- Ensure database exists and schema is created

### Template Matching Not Working
- Verify template images exist in `templates/` folder
- Check template file names match exactly
- Ensure screen resolution matches template resolution

### OCR Errors
- Install Tesseract OCR
- Set `TESSERACT_CMD` in `.env` if needed
- Check image quality and region coordinates

### Automation Not Working
- Verify target application is running
- Check window titles match configuration
- Ensure proper permissions for UI automation

## Next Steps

After running the examples:

1. Review the code to understand the framework structure
2. Customize for your specific automation needs
3. Set up multiple worker nodes for distributed processing
4. Configure web dashboard for monitoring
5. Implement your own state machine logic

For more information, see the `docs/` directory for detailed documentation.

