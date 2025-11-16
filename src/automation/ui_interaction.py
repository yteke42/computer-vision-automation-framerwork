"""
UI interaction automation
Mouse clicks, keyboard input, and UI element interaction
Configurable for any desktop application
"""

import pyautogui
import time
import logging
from typing import Optional, Tuple, Callable, List
from ..vision import template_matcher

logger = logging.getLogger(__name__)

# Configure PyAutoGUI
pyautogui.FAILSAFE = False  # Disable failsafe for automation
pyautogui.PAUSE = 0.1  # Small pause between actions


def click_at_position(x: int, y: int, duration: float = 0.5, button: str = 'left') -> bool:
    """
    Click at a specific screen position
    
    Args:
        x: X coordinate
        y: Y coordinate
        duration: Duration of mouse movement in seconds
        button: Mouse button ('left', 'right', 'middle')
        
    Returns:
        True if successful, False otherwise
    """
    try:
        pyautogui.moveTo(x, y, duration=duration)
        pyautogui.click(button=button)
        logger.debug(f"Clicked at ({x}, {y})")
        return True
    except Exception as e:
        logger.error(f"Error clicking at ({x}, {y}): {e}")
        return False


def press(key: str, presses: int = 1, interval: float = 0.0) -> bool:
    """
    Press a keyboard key
    
    Args:
        key: Key to press (e.g., 'enter', 'tab', 'space')
        presses: Number of times to press
        interval: Time between presses
        
    Returns:
        True if successful, False otherwise
    """
    try:
        pyautogui.press(key, presses=presses, interval=interval)
        logger.debug(f"Pressed key: {key} ({presses} times)")
        return True
    except Exception as e:
        logger.error(f"Error pressing key {key}: {e}")
        return False


def write(text: str, interval: float = 0.0) -> bool:
    """
    Type text using keyboard
    
    Args:
        text: Text to type
        interval: Time between keystrokes
        
    Returns:
        True if successful, False otherwise
    """
    try:
        pyautogui.write(text, interval=interval)
        logger.debug(f"Typed text: {text[:20]}...")
        return True
    except Exception as e:
        logger.error(f"Error typing text: {e}")
        return False


def press_template(template_name: str, threshold: float = 0.7, timeout: int = 10) -> bool:
    """
    Find and click on a template image
    
    Args:
        template_name: Name of template file
        threshold: Minimum match confidence (0.0-1.0)
        timeout: Maximum time to wait for template (seconds)
        
    Returns:
        True if template found and clicked, False otherwise
    """
    try:
        position = template_matcher.find_template_position(template_name, threshold=threshold, timeout=timeout)
        if position:
            x, y = position
            click_at_position(x, y)
            logger.info(f"Clicked template: {template_name} at ({x}, {y})")
            return True
        else:
            logger.warning(f"Template not found: {template_name}")
            return False
    except Exception as e:
        logger.error(f"Error pressing template {template_name}: {e}")
        return False


def press_template_fast(template_name: str, threshold: float = 0.7) -> bool:
    """
    Quickly find and click on a template (no timeout wait)
    
    Args:
        template_name: Name of template file
        threshold: Minimum match confidence
        
    Returns:
        True if template found and clicked, False otherwise
    """
    try:
        position = template_matcher.find_template_position(template_name, threshold=threshold, timeout=1)
        if position:
            x, y = position
            pyautogui.click(x, y)  # Fast click without move
            logger.debug(f"Fast clicked template: {template_name}")
            return True
        return False
    except Exception as e:
        logger.error(f"Error fast clicking template {template_name}: {e}")
        return False


def press_template_with_retry(template_name: str, threshold: float = 0.7, 
                              max_attempts: int = 5, delay: float = 1.0) -> bool:
    """
    Find and click on a template with retry mechanism
    
    Args:
        template_name: Name of template file
        threshold: Minimum match confidence
        max_attempts: Maximum number of retry attempts
        delay: Delay between attempts (seconds)
        
    Returns:
        True if template found and clicked, False otherwise
    """
    for attempt in range(1, max_attempts + 1):
        if press_template(template_name, threshold=threshold, timeout=int(delay)):
            return True
        if attempt < max_attempts:
            logger.debug(f"Retry {attempt}/{max_attempts} for template: {template_name}")
            time.sleep(delay)
    
    logger.warning(f"Failed to find template {template_name} after {max_attempts} attempts")
    return False


def safe_click(x: int, y: int, state_check_func: Optional[Callable[[], bool]] = None) -> bool:
    """
    Safely click at position, checking state before clicking
    
    Args:
        x: X coordinate
        y: Y coordinate
        state_check_func: Optional function to check if still in correct state
        
    Returns:
        True if clicked successfully, False otherwise
    """
    try:
        if state_check_func and not state_check_func():
            logger.debug(f"State check failed, skipping click at ({x}, {y})")
            return False
        
        pyautogui.moveTo(x, y)
        pyautogui.click()
        logger.debug(f"Safe clicked at ({x}, {y})")
        return True
    except Exception as e:
        logger.error(f"Error in safe click at ({x}, {y}): {e}")
        return False


def move_to_position(x: int, y: int, duration: float = 0.5) -> bool:
    """
    Move mouse to position without clicking
    
    Args:
        x: X coordinate
        y: Y coordinate
        duration: Duration of movement
        
    Returns:
        True if successful, False otherwise
    """
    try:
        pyautogui.moveTo(x, y, duration=duration)
        return True
    except Exception as e:
        logger.error(f"Error moving to ({x}, {y}): {e}")
        return False


def drag_mouse(start_x: int, start_y: int, end_x: int, end_y: int, 
               duration: float = 1.0, button: str = 'left') -> bool:
    """
    Drag mouse from start to end position
    
    Args:
        start_x: Start X coordinate
        start_y: Start Y coordinate
        end_x: End X coordinate
        end_y: End Y coordinate
        duration: Duration of drag
        button: Mouse button to hold
        
    Returns:
        True if successful, False otherwise
    """
    try:
        pyautogui.moveTo(start_x, start_y, duration=0.1)
        pyautogui.dragTo(end_x, end_y, duration=duration, button=button)
        logger.debug(f"Dragged from ({start_x}, {start_y}) to ({end_x}, {end_y})")
        return True
    except Exception as e:
        logger.error(f"Error dragging mouse: {e}")
        return False


def scroll(x: int, y: int, clicks: int = 3, direction: str = 'down') -> bool:
    """
    Scroll at a specific position
    
    Args:
        x: X coordinate
        y: Y coordinate
        clicks: Number of scroll clicks
        direction: 'up' or 'down'
        
    Returns:
        True if successful, False otherwise
    """
    try:
        pyautogui.moveTo(x, y)
        if direction == 'down':
            pyautogui.scroll(-clicks, x=x, y=y)
        else:
            pyautogui.scroll(clicks, x=x, y=y)
        logger.debug(f"Scrolled {direction} at ({x}, {y})")
        return True
    except Exception as e:
        logger.error(f"Error scrolling: {e}")
        return False


def perform_initial_setup():
    """
    Perform initial setup actions (configurable)
    This is a placeholder for application-specific initial actions
    Override in your application configuration
    """
    logger.debug("Performing initial setup actions")
    # Application-specific implementation
    pass


def perform_main_action():
    """
    Perform main action (configurable)
    This is a placeholder for application-specific main actions
    Override in your application configuration
    """
    logger.debug("Performing main action")
    # Application-specific implementation
    pass


def perform_secondary_action():
    """
    Perform secondary action (configurable)
    This is a placeholder for application-specific secondary actions
    Override in your application configuration
    """
    logger.debug("Performing secondary action")
    # Application-specific implementation
    pass


def perform_periodic_action():
    """
    Perform periodic action (configurable)
    This is a placeholder for application-specific periodic actions
    Override in your application configuration
    """
    logger.debug("Performing periodic action")
    # Application-specific implementation
    pass


def perform_frequent_action():
    """
    Perform frequent action (configurable)
    This is a placeholder for application-specific frequent actions
    Override in your application configuration
    """
    logger.debug("Performing frequent action")
    # Application-specific implementation
    pass


def click_multiple_positions(positions: List[Tuple[int, int]], delay: float = 0.5) -> bool:
    """
    Click multiple positions in sequence
    
    Args:
        positions: List of (x, y) tuples
        delay: Delay between clicks
        
    Returns:
        True if all clicks successful, False otherwise
    """
    try:
        for x, y in positions:
            if not click_at_position(x, y, duration=0.1):
                return False
            time.sleep(delay)
        return True
    except Exception as e:
        logger.error(f"Error clicking multiple positions: {e}")
        return False


def wait_for_template(template_name: str, threshold: float = 0.7, 
                     timeout: int = 30, check_interval: float = 1.0) -> bool:
    """
    Wait for a template to appear on screen
    
    Args:
        template_name: Name of template file
        threshold: Minimum match confidence
        timeout: Maximum time to wait (seconds)
        check_interval: Time between checks (seconds)
        
    Returns:
        True if template found, False if timeout
    """
    start_time = time.time()
    while time.time() - start_time < timeout:
        found, score, _ = template_matcher.match_template(template_name, threshold=threshold)
        if found:
            logger.info(f"Template {template_name} found (score: {score:.2f})")
            return True
        time.sleep(check_interval)
    
    logger.warning(f"Timeout waiting for template {template_name}")
    return False
