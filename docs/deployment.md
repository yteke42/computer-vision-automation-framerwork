# Deployment Guide

## Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Tesseract OCR
- OpenCV dependencies

## Installation

### Main Server Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up database:**
   ```bash
   psql -U postgres -f src/database/schema.sql
   ```

3. **Configure environment:**
   ```bash
   cp ENV_EXAMPLE.txt .env
   # Edit .env with your database credentials
   ```

4. **Start web dashboard:**
   ```bash
   python examples/web_dashboard_example.py
   ```

The web dashboard will be accessible at `http://localhost:5000` (or configured host/port).

## Worker Node Deployment

Workers run Python scripts directly - no executables or special builds required. This approach provides:
- **Simplicity**: Easy to deploy and update
- **Transparency**: Code is visible and debuggable
- **Flexibility**: Easy to customize per worker
- **Cross-platform**: Works on Windows, Linux, and macOS

### Worker Node Requirements

Each worker machine needs:
- Python 3.8+ installed
- All project dependencies installed
- Database network access
- Project code (cloned repo or copied files)
- Templates folder with UI template images

### Setting Up a Worker Node

#### Option 1: Clone Repository (Recommended)

1. **Clone the repository on worker machine:**
   ```bash
   git clone <repository-url>
   cd computer-vision-automation-framerwork
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cp ENV_EXAMPLE.txt .env
   # Edit .env with database connection details
   # Ensure DB_HOST points to your main database server
   ```

4. **Add template images:**
   - Place your UI template images in `templates/` folder
   - Templates should be PNG format with transparent backgrounds

5. **Start worker:**
   ```bash
   # Continuous processing mode
   python examples/worker_node_example.py --mode loop
   
   # Or simple mode (process one task)
   python examples/worker_node_example.py --mode simple
   ```

#### Option 2: Copy Project Files

If you prefer not to clone the full repository:

1. **Copy project files to worker:**
   ```bash
   # Copy entire project directory
   scp -r computer-vision-automation-framerwork/ user@worker-machine:/path/to/
   ```

2. **Follow steps 2-5 from Option 1**

### Worker Node Configuration

Each worker needs access to:
- **Database**: Configure `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` in `.env`
- **Templates**: UI template images in `templates/` folder
- **Network**: LAN connection to database server (if database is remote)

### Running Multiple Workers

You can run multiple workers on:
- **Same machine**: Run multiple instances (each will have unique hostname)
- **Different machines**: Deploy to multiple machines on the same network
- **Mixed setup**: Combination of both

Each worker automatically:
- Registers itself using hostname
- Fetches tasks from the shared database
- Updates progress in real-time
- Sends heartbeat to indicate it's alive

### Worker Node Lifecycle

1. **Startup:**
   - Worker registers itself in database
   - Begins polling for available tasks

2. **Task Processing:**
   - Worker fetches next available task (using `SELECT FOR UPDATE SKIP LOCKED`)
   - Executes task workflow (runs Python scripts)
   - Updates progress in database
   - Releases task when complete or on error

3. **Heartbeat:**
   - Worker sends heartbeat every 30 seconds
   - Indicates worker is alive and processing

4. **Shutdown:**
   - Worker unregisters itself from database
   - Releases any assigned tasks

### Monitoring Workers

Monitor workers through:
- **Web Dashboard**: View active workers and their assigned tasks
- **Database**: Query `nodes` table for worker status
- **Logs**: Check worker log files for detailed information

### Troubleshooting Worker Deployment

#### Worker Not Connecting to Database
- Verify database is running and accessible
- Check `.env` configuration (host, port, credentials)
- Test connection: `psql -h <host> -U <user> -d <database>`

#### Worker Not Getting Tasks
- Verify tasks exist in database: `SELECT * FROM tasks WHERE is_running = FALSE AND progress < 100`
- Check worker is registered: `SELECT * FROM nodes WHERE is_active = TRUE`
- Verify database connection is working

#### Templates Not Found
- Ensure `templates/` folder exists in project root
- Verify template images are PNG format
- Check template file names match code references

#### Python Import Errors
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check Python path includes project root
- Ensure `src/` directory structure is intact

## Production Considerations

### Security
- Use strong database passwords
- Restrict database access to worker IPs
- Consider VPN for remote workers
- Use environment variables for sensitive data

### Performance
- Monitor database connection pool usage
- Adjust worker count based on task load
- Consider database indexing for large task volumes
- Monitor memory usage on workers

### Reliability
- Set up process monitoring (systemd, supervisor, etc.)
- Implement automatic restart on failure
- Monitor worker heartbeats
- Set up alerting for worker failures

### Scaling
- Add more workers to increase throughput
- Use load balancing for web dashboard
- Consider database read replicas for heavy read workloads
- Monitor database connection limits

## Configuration

Configure database and application settings in `.env` file. See `ENV_EXAMPLE.txt` for all available options.

Key configuration options:
- Database connection settings
- Web dashboard host and port
- Tesseract OCR path
- Application-specific settings
- Worker node settings
