"""
Automation components example
Examples of using UI automation features (clicks, keyboard, window management)
"""

import sys
import os
import time

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.automation import (
    ui_interaction,
    window_manager,
    session_manager,
    session_terminator,
    popup_handler,
    form_handler
)
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def example_ui_interaction():
    """Example: UI interaction (clicks, keyboard)"""
    logger.info("Example: UI interaction")
    
    # Click at a position
    x, y = 500, 300
    logger.info(f"Clicking at position ({x}, {y})")
    ui_interaction.click_at_position(x, y)
    time.sleep(0.5)
    
    # Safe click with retry
    ui_interaction.safe_click(x, y, retries=3)
    time.sleep(0.5)
    
    # Press a key
    logger.info("Pressing Enter key")
    ui_interaction.press('enter')
    time.sleep(0.5)
    
    # Type text
    logger.info("Typing text")
    ui_interaction.write("Hello, World!", interval=0.1)
    time.sleep(0.5)
    
    # Click on template (if template exists)
    # ui_interaction.press_template('example_template.png')
    
    # Wait for template to appear
    # position = ui_interaction.wait_for_template('example_template.png', timeout=10)
    # if position:
    #     logger.info(f"Template appeared at: {position}")

def example_window_management():
    """Example: Window management"""
    logger.info("Example: Window management")
    
    # Get window by title
    window_title = "Example Application"  # Replace with your application window title
    window = window_manager.get_window_by_title(window_title)
    
    if window:
        logger.info(f"Found window: {window.title}")
        
        # Focus window
        window_manager.focus_window(window_title)
        logger.info("Window focused")
        time.sleep(0.5)
        
        # Get window position
        pos = window_manager.get_window_position(window_title)
        logger.info(f"Window position: {pos}")
        
        # Get window size
        size = window_manager.get_window_size(window_title)
        logger.info(f"Window size: {size}")
        
        # Move window to top-left
        window_manager.move_application_window_top_left(window_title)
        logger.info("Window moved to top-left")
        time.sleep(0.5)
        
        # Maximize window
        # window_manager.maximize_window(window_title)
        
        # Minimize window
        # window_manager.minimize_window(window_title)
    else:
        logger.warning(f"Window '{window_title}' not found")

def example_session_management():
    """Example: Session management"""
    logger.info("Example: Session management")
    
    # Initialize a session
    credentials = "username:password"  # Replace with actual credentials
    
    logger.info("Initializing session...")
    try:
        session_manager.initialize_session(credentials)
        logger.info("✓ Session initialized successfully")
    except Exception as e:
        logger.error(f"✗ Session initialization failed: {e}")
        return
    
    time.sleep(2)
    
    # Terminate session
    logger.info("Terminating session...")
    try:
        session_terminator.terminate_session()
        logger.info("✓ Session terminated successfully")
    except Exception as e:
        logger.error(f"✗ Session termination failed: {e}")

def example_popup_handling():
    """Example: Popup handling"""
    logger.info("Example: Popup handling")
    
    # Handle a popup
    handled = popup_handler.handle_popup()
    if handled:
        logger.info("✓ Popup handled")
    else:
        logger.info("No popup found")
    
    # Dismiss all popups
    popup_handler.dismiss_all_popups()
    logger.info("Attempted to dismiss all popups")
    
    # Wait for popup and handle
    # handled = popup_handler.wait_for_popup_and_handle(timeout=5)
    # if handled:
    #     logger.info("✓ Popup appeared and was handled")

def example_form_handling():
    """Example: Form handling"""
    logger.info("Example: Form handling")
    
    # Fill a form field
    field_name = "username"
    value = "example_user"
    form_handler.fill_form_field(field_name, value)
    logger.info(f"Filled field '{field_name}' with '{value}'")
    
    # Fill multiple fields
    form_data = {
        "username": "example_user",
        "password": "example_pass",
        "email": "example@email.com"
    }
    form_handler.fill_form(form_data)
    logger.info("Filled form with multiple fields")
    
    # Submit form
    form_handler.submit_form()
    logger.info("Form submitted")
    
    # Fill and submit in one call
    # form_handler.fill_and_submit_form(form_data)

if __name__ == "__main__":
    print("=" * 60)
    print("Automation Components Examples")
    print("=" * 60)
    print()
    print("WARNING: These examples will interact with your system!")
    print("Make sure you have a test application open if needed.")
    print()
    
    response = input("Continue? (yes/no): ")
    if response.lower() != 'yes':
        print("Examples cancelled.")
        exit()
    
    print()
    
    # Example 1: UI interaction
    print("1. UI interaction examples...")
    print("   (Will click and type - make sure you're ready)")
    time.sleep(2)
    example_ui_interaction()
    print()
    
    # Example 2: Window management
    print("2. Window management examples...")
    example_window_management()
    print()
    
    # Example 3: Session management (commented out - requires actual application)
    # print("3. Session management examples...")
    # example_session_management()
    # print()
    
    # Example 4: Popup handling
    print("4. Popup handling examples...")
    example_popup_handling()
    print()
    
    # Example 5: Form handling
    print("5. Form handling examples...")
    example_form_handling()
    print()
    
    print("=" * 60)
    print("Automation examples completed!")
    print("=" * 60)

