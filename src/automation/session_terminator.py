"""
Session termination
Handles clean session shutdown and cleanup
Configurable for any desktop application
"""

import time
import logging
import os
from typing import Optional
from .window_manager import move_application_window_top_left, focus_window
from .ui_interaction import click_at_position, wait_for_template
from ..utils.process_monitor import wait_for_process
from ..vision import template_matcher

logger = logging.getLogger(__name__)

# Configuration via environment variables
TARGET_WINDOW_TITLE = os.getenv('TARGET_WINDOW_TITLE', 'Target Application')
CLIENT_WINDOW_TITLE = os.getenv('CLIENT_WINDOW_TITLE', 'Client Application')
CLIENT_PROCESS_NAME = os.getenv('CLIENT_PROCESS_NAME', 'ClientApplication.exe')

# Logout coordinates (configurable)
PROFILE_BUTTON_X = int(os.getenv('PROFILE_BUTTON_X', '1260'))
PROFILE_BUTTON_Y = int(os.getenv('PROFILE_BUTTON_Y', '16'))
LOGOUT_BUTTON_X = int(os.getenv('LOGOUT_BUTTON_X', '671'))
LOGOUT_BUTTON_Y = int(os.getenv('LOGOUT_BUTTON_Y', '408'))


def terminate_session() -> bool:
    """
    Terminate the current session (logout)
    
    Returns:
        True if session terminated successfully, False otherwise
    """
    try:
        logger.info("Starting session termination...")
        
        # Move window to top-left for consistent positioning
        move_application_window_top_left(TARGET_WINDOW_TITLE)
        time.sleep(2)
        
        # Click on profile/settings area
        logger.info("Clicking on profile area...")
        click_at_position(PROFILE_BUTTON_X, PROFILE_BUTTON_Y, duration=0.5)
        time.sleep(2)
        
        # Click logout button
        logger.info("Looking for logout button...")
        click_at_position(LOGOUT_BUTTON_X, LOGOUT_BUTTON_Y, duration=0.5)
        time.sleep(2)
        
        logger.info("Logout completed, waiting for confirmation...")
        
        # Wait for client to appear to confirm logout
        if CLIENT_PROCESS_NAME:
            if wait_for_process(CLIENT_PROCESS_NAME, timeout=30):
                logger.info("Logout confirmed - Client is ready for next session")
                return True
            else:
                logger.warning("Client did not appear after logout, but continuing...")
                return True
        
        logger.info("Session termination completed")
        return True
        
    except Exception as e:
        logger.error(f"Session termination failed: {e}")
        return False


def terminate_session_by_template(logout_template: str, timeout: int = 30) -> bool:
    """
    Terminate session by finding and clicking a logout template
    
    Args:
        logout_template: Template image name for logout button
        timeout: Maximum time to wait for template
        
    Returns:
        True if session terminated successfully, False otherwise
    """
    try:
        logger.info("Starting session termination via template...")
        
        # Move window to top-left
        move_application_window_top_left(TARGET_WINDOW_TITLE)
        time.sleep(2)
        
        # Wait for and click logout template
        if wait_for_template(logout_template, timeout=timeout):
            from .ui_interaction import press_template
            if press_template(logout_template):
                logger.info("Logout template clicked")
                time.sleep(2)
                
                # Wait for confirmation
                if CLIENT_PROCESS_NAME:
                    wait_for_process(CLIENT_PROCESS_NAME, timeout=30)
                
                logger.info("Session termination completed")
                return True
        
        logger.warning(f"Logout template {logout_template} not found")
        return False
        
    except Exception as e:
        logger.error(f"Session termination failed: {e}")
        return False


def force_terminate_session() -> bool:
    """
    Force terminate session by killing processes
    
    Returns:
        True if processes terminated, False otherwise
    """
    try:
        logger.info("Force terminating session...")
        
        from ..utils import kill_process_by_name
        
        # Kill target process
        target_process = os.getenv('TARGET_PROCESS_NAME', 'TargetApplication.exe')
        kill_process_by_name(target_process)
        
        # Kill client process if different
        if CLIENT_PROCESS_NAME and CLIENT_PROCESS_NAME != target_process:
            kill_process_by_name(CLIENT_PROCESS_NAME)
        
        logger.info("Session force terminated")
        return True
        
    except Exception as e:
        logger.error(f"Force termination failed: {e}")
        return False


def cleanup_session() -> bool:
    """
    Clean up session resources (close dialogs, reset state)
    
    Returns:
        True if cleanup successful, False otherwise
    """
    try:
        logger.info("Cleaning up session...")
        
        # Close any open dialogs
        from .popup_handler import dismiss_all_popups
        
        popup_templates = os.getenv('CLEANUP_POPUP_TEMPLATES', '').split(',')
        if popup_templates and popup_templates[0]:
            dismiss_all_popups([t.strip() for t in popup_templates if t.strip()])
        
        # Reset window position
        move_application_window_top_left(TARGET_WINDOW_TITLE)
        
        logger.info("Session cleanup completed")
        return True
        
    except Exception as e:
        logger.error(f"Session cleanup failed: {e}")
        return False
