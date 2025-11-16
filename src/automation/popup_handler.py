"""
Popup and dialog handler
Detects and handles popup windows and dialogs
Configurable for any desktop application
"""

import time
import logging
import os
from typing import List, Optional
from ..vision import template_matcher
from .ui_interaction import click_at_position, press_template
from .window_manager import move_application_window_top_left

logger = logging.getLogger(__name__)

# Configuration
TARGET_WINDOW_TITLE = os.getenv('TARGET_WINDOW_TITLE', 'Target Application')
MAX_CONSECUTIVE_FAILURES = int(os.getenv('POPUP_MAX_FAILURES', '5'))
POPUP_CHECK_INTERVAL = float(os.getenv('POPUP_CHECK_INTERVAL', '1.0'))


def handle_popup(popup_template: str, threshold: float = 0.7, 
                click_position: Optional[tuple[int, int]] = None) -> bool:
    """
    Handle a single popup dialog
    
    Args:
        popup_template: Template image name for the popup
        threshold: Minimum match confidence
        click_position: Optional fixed position to click. If None, uses template center
        
    Returns:
        True if popup handled, False otherwise
    """
    try:
        found, score, location = template_matcher.match_template(popup_template, threshold=threshold)
        if found:
            logger.info(f"Found popup {popup_template} (score: {score:.2f})")
            
            if click_position:
                # Use fixed position
                x, y = click_position
                click_at_position(x, y)
            else:
                # Use template center
                position = template_matcher.find_template_position(popup_template, threshold=threshold)
                if position:
                    x, y = position
                    click_at_position(x, y)
                else:
                    logger.warning(f"Could not find position for popup {popup_template}")
                    return False
            
            time.sleep(2)
            logger.info(f"Popup {popup_template} handled")
            return True
        
        return False
    except Exception as e:
        logger.error(f"Error handling popup {popup_template}: {e}")
        return False


def dismiss_all_popups(popup_templates: List[str], threshold: float = 0.7) -> int:
    """
    Dismiss all visible popups from a list of templates
    
    Args:
        popup_templates: List of popup template names to check
        threshold: Minimum match confidence
        
    Returns:
        Number of popups dismissed
    """
    dismissed_count = 0
    consecutive_failures = 0
    max_failures = MAX_CONSECUTIVE_FAILURES
    
    logger.info("Checking for popup windows...")
    
    while consecutive_failures < max_failures:
        popup_found = False
        move_application_window_top_left(TARGET_WINDOW_TITLE)
        
        # Check each popup template
        for template in popup_templates:
            if handle_popup(template, threshold=threshold):
                dismissed_count += 1
                consecutive_failures = 0  # Reset failure counter
                popup_found = True
                break  # Handle one at a time
        
        if not popup_found:
            consecutive_failures += 1
            if consecutive_failures >= max_failures:
                logger.info(f"No popups found for {max_failures} consecutive checks. Stopping.")
                break
            time.sleep(POPUP_CHECK_INTERVAL)
        else:
            consecutive_failures = 0  # Reset when popup found
    
    logger.info(f"Popup handling complete. Dismissed {dismissed_count} popups.")
    return dismissed_count


def wait_for_popup_and_handle(popup_template: str, timeout: int = 30, 
                              threshold: float = 0.7) -> bool:
    """
    Wait for a popup to appear and handle it
    
    Args:
        popup_template: Template image name for the popup
        timeout: Maximum time to wait (seconds)
        threshold: Minimum match confidence
        
    Returns:
        True if popup appeared and was handled, False if timeout
    """
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        if handle_popup(popup_template, threshold=threshold):
            return True
        time.sleep(1)
    
    logger.warning(f"Timeout waiting for popup {popup_template}")
    return False


def handle_popup_windows() -> int:
    """
    Handle common popup windows (configurable via environment)
    
    Returns:
        Number of popups handled
    """
    # Get popup templates from environment
    popup_templates_str = os.getenv('POPUP_TEMPLATES', '')
    
    if not popup_templates_str:
        # Default popup templates (can be overridden)
        popup_templates = [
            'popup1.png',
            'popup2.png',
            'popup3.png',
            'close_button.png'
        ]
    else:
        popup_templates = [t.strip() for t in popup_templates_str.split(',') if t.strip()]
    
    return dismiss_all_popups(popup_templates)


def check_and_dismiss_popup(popup_template: str, priority: int = 1) -> bool:
    """
    Check for a specific popup and dismiss it (with priority handling)
    
    Args:
        popup_template: Template image name
        priority: Priority level (higher = checked first)
        
    Returns:
        True if popup found and dismissed, False otherwise
    """
    # Priority is handled by call order in dismiss_all_popups
    return handle_popup(popup_template)


def handle_error_dialog(error_template: str, dismiss_template: Optional[str] = None) -> bool:
    """
    Handle error dialogs specifically
    
    Args:
        error_template: Template for error dialog
        dismiss_template: Optional template for dismiss button. If None, clicks error dialog center
        
    Returns:
        True if error dialog handled, False otherwise
    """
    try:
        found, score, _ = template_matcher.match_template(error_template, threshold=0.7)
        if found:
            logger.info(f"Error dialog detected: {error_template}")
            
            if dismiss_template:
                position = template_matcher.find_template_position(dismiss_template, threshold=0.7)
                if position:
                    click_at_position(*position)
                    logger.info("Error dialog dismissed")
                    return True
            else:
                # Click error dialog center
                position = template_matcher.find_template_position(error_template, threshold=0.7)
                if position:
                    click_at_position(*position)
                    logger.info("Error dialog dismissed")
                    return True
        
        return False
    except Exception as e:
        logger.error(f"Error handling error dialog: {e}")
        return False
