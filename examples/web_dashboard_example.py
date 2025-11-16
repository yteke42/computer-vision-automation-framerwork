"""
Web dashboard example
Example of running the web monitoring dashboard
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.web import init_app
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_web_dashboard():
    """
    Run the web dashboard
    
    The dashboard will be accessible at:
    - Local: http://localhost:5000
    - Network: http://<your-ip>:5000
    
    Configure host and port via environment variables:
    - WEB_HOST (default: 0.0.0.0)
    - WEB_PORT (default: 5000)
    """
    logger.info("Starting web dashboard...")
    
    # Initialize the Flask app
    app = init_app()
    
    # Get configuration
    host = os.getenv('WEB_HOST', '0.0.0.0')
    port = int(os.getenv('WEB_PORT', '5000'))
    
    logger.info(f"🌐 Web dashboard starting...")
    logger.info(f"📱 Access from other computers: http://{host}:{port}")
    logger.info(f"💻 Local access: http://localhost:{port}")
    logger.info(f"⏹️  Press Ctrl+C to stop")
    
    # Run the Flask app
    app.run(host=host, port=port, debug=False)

if __name__ == "__main__":
    print("=" * 60)
    print("Web Dashboard Example")
    print("=" * 60)
    print()
    print("Starting web dashboard...")
    print("Make sure your database is configured in .env file")
    print()
    
    try:
        run_web_dashboard()
    except KeyboardInterrupt:
        print("\nDashboard stopped by user")
    except Exception as e:
        print(f"\nError: {e}")
        print("Make sure:")
        print("  1. Database is running and configured")
        print("  2. .env file exists with correct settings")
        print("  3. Required packages are installed")
