# Computer Vision Automation Framework

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.5+-green.svg)](https://opencv.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-12+-blue.svg)](https://www.postgresql.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-red.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A distributed automation system using OpenCV template matching, OCR-based state detection, and PostgreSQL for concurrent task management across multiple nodes with real-time monitoring through LAN connection and error recovery.

## ⚠️ Disclaimer

This repository contains a sanitized, framework-style version of a larger production automation system I built.

The original system cannot be shared publicly, so this repo contains a clean, reorganized, and extensible version designed for demonstration and portfolio purposes.

Some modules may require small adjustments to work end-to-end depending on your environment and setup.

## 🎯 Features

- **Computer Vision**: OpenCV template matching for UI element detection
- **OCR Integration**: Tesseract OCR for dynamic text extraction  
- **State Machine**: Complex workflow automation with state detection
- **Distributed System**: Multi-node task distribution with conflict prevention (SELECT FOR UPDATE SKIP LOCKED)
- **Database**: PostgreSQL with connection pooling for concurrent operations
- **Web Dashboard**: Flask-based real-time monitoring interface with dark/light theme
- **Error Recovery**: Automated error handling and process recovery
- **REST API**: Full RESTful API for task management
- **Comprehensive Testing**: Unit tests with pytest

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Worker Nodes"
        W1[Worker Node 1]
        W2[Worker Node 2]
        W3[Worker Node N]
    end
    
    subgraph "Core System"
        AE[Automation Engine]
        SM[State Machine]
        TO[Task Orchestrator]
    end
    
    subgraph "Vision System"
        TM[Template Matcher]
        OCR[OCR Engine]
        IP[Image Processor]
    end
    
    subgraph "Automation Layer"
        UI[UI Interaction]
        WM[Window Manager]
        SM2[Session Manager]
    end
    
    subgraph "Database"
        DB[(PostgreSQL)]
        CP[Connection Pool]
        TR[Task Repository]
    end
    
    subgraph "Web Interface"
        WD[Web Dashboard]
        API[REST API]
    end
    
    W1 --> AE
    W2 --> AE
    W3 --> AE
    AE --> SM
    AE --> TO
    SM --> TM
    SM --> OCR
    SM --> IP
    SM --> UI
    SM --> WM
    SM --> SM2
    TO --> TR
    TR --> CP
    CP --> DB
    WD --> API
    API --> TR
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Tesseract OCR

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd computer-vision-automation-framerwork

# Install dependencies
pip install -r requirements.txt

# Set up database
psql -U postgres -f src/database/schema.sql

# Configure environment
# Copy ENV_EXAMPLE.txt to .env (or create .env manually)
cp ENV_EXAMPLE.txt .env
# Edit .env with your database credentials
```

### Usage

```bash
# Start worker node (processes tasks from database)
python examples/worker_node_example.py --mode loop

# Start web dashboard (in another terminal)
python examples/web_dashboard_example.py
```

Access the web dashboard at `http://localhost:5000`

### Worker Deployment

Workers run Python scripts directly - no executables or special builds required. Each worker machine needs:

- Python 3.8+ and dependencies installed
- Project code (cloned repo or copied files)
- Database network access
- Templates folder with UI images

**Quick worker setup:**
```bash
# On worker machine
git clone <repo-url>
cd computer-vision-automation-framerwork
pip install -r requirements.txt
cp ENV_EXAMPLE.txt .env
# Edit .env with database connection details
python examples/worker_node_example.py --mode loop
```

See [Deployment Guide](docs/deployment.md) for detailed worker deployment instructions.

## 📁 Project Structure

```
computer-vision-automation-framerwork/
├── src/
│   ├── core/          # Core automation engine and state machine
│   │   ├── automation_engine.py
│   │   ├── state_machine.py
│   │   └── task_orchestrator.py
│   ├── vision/        # Computer vision (template matching, OCR)
│   │   ├── template_matcher.py
│   │   ├── ocr_engine.py
│   │   ├── screenshot_handler.py
│   │   └── image_processor.py
│   ├── automation/    # UI automation (clicks, keyboard, windows)
│   │   ├── ui_interaction.py
│   │   ├── window_manager.py
│   │   ├── session_manager.py
│   │   └── form_handler.py
│   ├── database/      # Database layer (PostgreSQL, connection pooling)
│   │   ├── connection_pool.py
│   │   ├── task_repository.py
│   │   └── schema.sql
│   ├── web/           # Web dashboard (Flask, REST API)
│   │   ├── app.py
│   │   └── api.py
│   ├── workers/       # Distributed worker nodes
│   │   ├── worker_node.py
│   │   └── task_executor.py
│   └── utils/         # Utilities (logging, error handling, etc.)
│       ├── logging_config.py
│       ├── error_handler.py
│       ├── pixel_finder.py
│       └── process_monitor.py
├── examples/          # Usage examples
│   ├── basic_automation.py
│   ├── screen_based_automation.py
│   ├── worker_node_example.py
│   └── complete_workflow_example.py
├── tests/             # Unit tests
├── docs/              # Documentation
└── templates/         # UI template images
```

## 💡 Use Cases

- **Desktop Application Automation**: Automate repetitive tasks in desktop applications
- **Multi-Machine Task Distribution**: Distribute tasks across multiple machines for parallel processing
- **Automated Testing Workflows**: Create automated test suites for GUI applications
- **Data Extraction**: Extract data from applications using OCR and computer vision
- **Process Monitoring**: Monitor and manage long-running automated processes
- **Workflow Automation**: Create complex multi-step automation workflows

## 🛠️ Tech Stack

- **Computer Vision**: OpenCV, Tesseract OCR
- **Automation**: PyAutoGUI, PyGetWindow
- **Database**: PostgreSQL, psycopg2 (connection pooling)
- **Web Framework**: Flask
- **Testing**: pytest, pytest-cov
- **Utilities**: NumPy, Pillow, psutil

## 📚 Documentation

- [Architecture Overview](docs/architecture.md) - System architecture and component details
- [API Reference](docs/api_reference.md) - REST API endpoint documentation
- [State Machine](docs/state_machine.md) - State machine workflow documentation
- [Deployment Guide](docs/deployment.md) - **Complete deployment guide including worker node setup**
- [Examples](examples/README.md) - Usage examples and tutorials

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_vision.py
```

## 🔧 Configuration

The framework is configured via environment variables. See `ENV_EXAMPLE.txt` for all available options. Copy it to `.env` and update with your actual values.

Key configuration options:
- Database connection settings
- Web dashboard host and port
- Tesseract OCR path
- Application-specific settings

## 🤝 Contributing

This is a portfolio project, but suggestions and feedback are welcome! If you find any issues or have ideas for improvements, please feel free to open an issue.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

Built as a demonstration of distributed systems, computer vision, and automation engineering skills.
