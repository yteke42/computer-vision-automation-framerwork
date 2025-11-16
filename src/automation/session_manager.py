"""
Session management
Handles application session initialization and navigation
Configurable for any desktop application
"""

import subprocess
import time
import logging
import os
import re
from typing import Optional, Dict, Any
from ..utils.process_monitor import wait_for_process, is_process_running
from ..vision import template_matcher
from .window_manager import focus_window, move_application_window_top_left
from .ui_interaction import click_at_position, write, press, wait_for_template, press_template
from .popup_handler import handle_popup_windows, dismiss_all_popups

logger = logging.getLogger(__name__)

# Configuration via environment variables
TARGET_PROCESS_NAME = os.getenv('TARGET_PROCESS_NAME', 'TargetApplication.exe')
TARGET_WINDOW_TITLE = os.getenv('TARGET_WINDOW_TITLE', 'Target Application')
CLIENT_PROCESS_NAME = os.getenv('CLIENT_PROCESS_NAME', 'ClientApplication.exe')
CLIENT_WINDOW_TITLE = os.getenv('CLIENT_WINDOW_TITLE', 'Client Application')
CLIENT_EXECUTABLE_PATH = os.getenv('CLIENT_EXECUTABLE_PATH', '')
INITIAL_SCREEN_TEMPLATE = os.getenv('INITIAL_SCREEN_TEMPLATE', 'initial_screen.png')
READY_SCREEN_TEMPLATE = os.getenv('READY_SCREEN_TEMPLATE', 'ready_screen.png')

# Login form configuration
USERNAME_FIELD_X = int(os.getenv('USERNAME_FIELD_X', '200'))
USERNAME_FIELD_Y = int(os.getenv('USERNAME_FIELD_Y', '266'))
TAB_COUNT_AFTER_PASSWORD = int(os.getenv('TAB_COUNT_AFTER_PASSWORD', '6'))


def parse_credentials(credentials: str) -> tuple:
    """
    Parse credentials string into username and password
    Default implementation: assumes format "username:password" or "username123" (password is digits)
    
    Args:
        credentials: Credentials string (format depends on application)
        
    Returns:
        Tuple of (username, password)
    """
    # Default: remove trailing digits as password
    if ':' in credentials:
        parts = credentials.split(':', 1)
        return parts[0], parts[1]
    else:
        # Assume format: username123 (password is trailing digits)
        username = re.sub(r'\d+$', '', credentials)
        password = credentials[len(username):] if len(credentials) > len(username) else ''
        return username, password


def start_client_application(executable_path: Optional[str] = None) -> bool:
    """
    Start the client application
    
    Args:
        executable_path: Path to executable. If None, uses CLIENT_EXECUTABLE_PATH
        
    Returns:
        True if started successfully, False otherwise
    """
    path = executable_path or CLIENT_EXECUTABLE_PATH
    if not path:
        logger.warning("No client executable path configured")
        return False
    
    try:
        logger.info(f"Starting client application: {path}")
        subprocess.Popen(path)
        time.sleep(5)  # Wait for application to start
        logger.info("Client application started")
        return True
    except Exception as e:
        logger.error(f"Error starting client application: {e}")
        return False


def wait_for_client_ready(timeout: int = 60) -> bool:
    """
    Wait for client application to be ready
    
    Args:
        timeout: Maximum time to wait (seconds)
        
    Returns:
        True if client is ready, False if timeout
    """
    logger.info(f"Waiting for {CLIENT_PROCESS_NAME} to start...")
    
    # Wait for process
    if not wait_for_process(CLIENT_PROCESS_NAME, timeout=timeout):
        logger.error(f"Timeout waiting for {CLIENT_PROCESS_NAME}")
        return False
    
    logger.info(f"{CLIENT_PROCESS_NAME} is running")
    
    # Wait and focus window
    time.sleep(5)
    focus_window(CLIENT_WINDOW_TITLE)
    
    # Wait for initial screen template
    logger.info("Waiting for initial screen...")
    if INITIAL_SCREEN_TEMPLATE:
        if not wait_for_template(INITIAL_SCREEN_TEMPLATE, timeout=timeout):
            logger.warning(f"Initial screen template {INITIAL_SCREEN_TEMPLATE} not found")
        else:
            logger.info("Initial screen detected")
    
    # Move window to top-left
    move_application_window_top_left(CLIENT_WINDOW_TITLE)
    logger.info("Client is ready!")
    
    return True


def authenticate(credentials: str, username_field: Optional[tuple[int, int]] = None) -> bool:
    """
    Authenticate/login to the application
    
    Args:
        credentials: Credentials string (format depends on parse_credentials)
        username_field: Optional (x, y) coordinates for username field
        
    Returns:
        True if authentication successful, False otherwise
    """
    try:
        username, password = parse_credentials(credentials)
        logger.info(f"Authenticating user: {username}")
        
        # Click username field
        field_x = username_field[0] if username_field else USERNAME_FIELD_X
        field_y = username_field[1] if username_field else USERNAME_FIELD_Y
        
        click_at_position(field_x, field_y, duration=0.5)
        
        # Enter username
        write(username)
        press('tab')
        
        # Enter password
        write(password)
        
        # Navigate to submit button (configurable tab count)
        for _ in range(TAB_COUNT_AFTER_PASSWORD):
            press('tab')
        
        # Submit
        press('enter')
        press('tab')
        press('enter')
        
        time.sleep(2)
        logger.info("Authentication completed")
        return True
    except Exception as e:
        logger.error(f"Authentication failed: {e}")
        return False


def navigate_initial_screens(ready_template: Optional[str] = None) -> bool:
    """
    Navigate through initial screens after login
    
    Args:
        ready_template: Template to wait for indicating ready state
        
    Returns:
        True if navigation successful, False otherwise
    """
    template = ready_template or READY_SCREEN_TEMPLATE
    
    logger.info(f"Waiting for {template}...")
    if not wait_for_template(template, timeout=30):
        logger.warning(f"Ready screen template {template} not found")
        return False
    
    logger.info(f"{template} found!")
    time.sleep(2)
    
    # Handle terms and conditions if present
    terms_template = os.getenv('TERMS_TEMPLATE', 'terms_screen.png')
    found_terms, score, _ = template_matcher.match_template(terms_template, threshold=0.7)
    if found_terms:
        logger.info("Terms and conditions screen detected")
        handle_terms_and_conditions()
    
    time.sleep(5)
    
    # Click initial navigation button
    nav_x = int(os.getenv('NAVIGATION_BUTTON_X', '40'))
    nav_y = int(os.getenv('NAVIGATION_BUTTON_Y', '400'))
    click_at_position(nav_x, nav_y, duration=0.2)
    time.sleep(2)
    
    # Wait for next screen
    next_screen_template = os.getenv('NEXT_SCREEN_TEMPLATE', 'next_screen.png')
    if not wait_for_template(next_screen_template, timeout=30):
        logger.warning(f"Next screen template {next_screen_template} not found")
        return False
    
    time.sleep(1)
    
    # Click continue button
    continue_x = int(os.getenv('CONTINUE_BUTTON_X', '262'))
    continue_y = int(os.getenv('CONTINUE_BUTTON_Y', '300'))
    click_at_position(continue_x, continue_y)
    
    # Wait and check if button still visible
    time.sleep(5)
    found, score, _ = template_matcher.match_template(next_screen_template, threshold=0.7)
    if found:
        logger.info("Button still visible, clicking again...")
        click_at_position(continue_x, continue_y)
    else:
        logger.info("Button disappeared, proceeding...")
    
    time.sleep(5)
    logger.info("Initial navigation completed")
    return True


def handle_terms_and_conditions():
    """Handle terms and conditions screen (configurable)"""
    try:
        # Scroll down
        scroll_start_x = int(os.getenv('TERMS_SCROLL_START_X', '846'))
        scroll_start_y = int(os.getenv('TERMS_SCROLL_START_Y', '96'))
        scroll_end_x = int(os.getenv('TERMS_SCROLL_END_X', '845'))
        scroll_end_y = int(os.getenv('TERMS_SCROLL_END_Y', '450'))
        
        from .ui_interaction import drag_mouse
        drag_mouse(scroll_start_x, scroll_start_y, scroll_end_x, scroll_end_y, duration=4.0, button='left')
        time.sleep(1)
        
        # Accept button
        accept_x = int(os.getenv('TERMS_ACCEPT_X', '557'))
        accept_y = int(os.getenv('TERMS_ACCEPT_Y', '614'))
        click_at_position(accept_x, accept_y, duration=0.5)
        time.sleep(2)
        
        logger.info("Terms and conditions handled")
    except Exception as e:
        logger.error(f"Error handling terms and conditions: {e}")


def wait_for_application_ready(timeout: int = 60) -> bool:
    """
    Wait for main application to be ready
    
    Args:
        timeout: Maximum time to wait (seconds)
        
    Returns:
        True if application is ready, False otherwise
    """
    logger.info(f"Waiting for {TARGET_PROCESS_NAME} to start...")
    
    if not wait_for_process(TARGET_PROCESS_NAME, timeout=timeout):
        logger.error(f"Timeout waiting for {TARGET_PROCESS_NAME}")
        return False
    
    logger.info(f"{TARGET_PROCESS_NAME} is running!")
    
    # Focus and position window
    focus_window(TARGET_WINDOW_TITLE)
    move_application_window_top_left(TARGET_WINDOW_TITLE)
    
    # Wait for ready template
    ready_template = os.getenv('APP_READY_TEMPLATE', 'ready_screen.png')
    logger.info(f"Waiting for {ready_template} to appear...")
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        found, score = template_matcher.match_template(ready_template, threshold=0.7)
        if found:
            logger.info(f"{ready_template} found! (score: {score:.2f})")
            time.sleep(2)
            
            # Check for popups
            popup_template = os.getenv('INITIAL_POPUP_TEMPLATE', 'initial_popup.png')
            found_popup, score_popup, _ = template_matcher.match_template(popup_template, threshold=0.7)
            if found_popup:
                move_application_window_top_left(TARGET_WINDOW_TITLE)
                popup_x = int(os.getenv('INITIAL_POPUP_X', '891'))
                popup_y = int(os.getenv('INITIAL_POPUP_Y', '92'))
                click_at_position(popup_x, popup_y)
                time.sleep(2)
            
            break
        
        # Handle popups while waiting
        handle_popup_windows()
        
        # Refocus window periodically
        if int(time.time() - start_time) % 10 == 0:
            focus_window(TARGET_WINDOW_TITLE)
        
        time.sleep(1)
    
    logger.info("Application is ready!")
    return True


def initialize_session(credentials: str) -> bool:
    """
    Initialize a complete session (start app, login, navigate)
    
    Args:
        credentials: Credentials string for authentication
        
    Returns:
        True if session initialized successfully, False otherwise
    """
    try:
        logger.info("Starting session initialization...")
        
        # Start client if configured
        if CLIENT_EXECUTABLE_PATH:
            if not start_client_application():
                return False
            
            if not wait_for_client_ready():
                return False
        
        # Authenticate
        if not authenticate(credentials):
            logger.error("Authentication failed")
            return False
        
        # Navigate initial screens
        if not navigate_initial_screens():
            logger.warning("Initial navigation had issues, continuing...")
        
        time.sleep(5)
        
        # Kill client process if configured
        if CLIENT_PROCESS_NAME and CLIENT_PROCESS_NAME != TARGET_PROCESS_NAME:
            import psutil
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    if proc.info['name'] and CLIENT_PROCESS_NAME.lower() in proc.info['name'].lower():
                        proc.kill()
                        logger.info(f"Killed process: {CLIENT_PROCESS_NAME}")
                        break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        
        # Handle popups
        handle_popup_windows()
        
        # Wait for main application
        if not wait_for_application_ready():
            return False
        
        time.sleep(2)
        logger.info("Session initialization completed successfully")
        return True
        
    except KeyboardInterrupt:
        logger.info("Session initialization stopped by user")
        return False
    except Exception as e:
        logger.error(f"Session initialization failed: {e}")
        return False
