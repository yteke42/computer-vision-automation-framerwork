"""
Window management
Handles window focus, positioning, and activation
Configurable for any desktop application
"""

import pygetwindow as gw
import time
import logging
import os
from typing import Optional, List

logger = logging.getLogger(__name__)

# Configuration via environment variables
TARGET_WINDOW_TITLE = os.getenv('TARGET_WINDOW_TITLE', 'Target Application')
TARGET_PROCESS_NAME = os.getenv('TARGET_PROCESS_NAME', 'TargetApplication.exe')
WINDOW_POSITION_X = int(os.getenv('WINDOW_POSITION_X', '0'))
WINDOW_POSITION_Y = int(os.getenv('WINDOW_POSITION_Y', '0'))


def focus_window(window_title: Optional[str] = None) -> bool:
    """
    Focus/activate a window by title
    
    Args:
        window_title: Window title to focus. If None, uses TARGET_WINDOW_TITLE
        
    Returns:
        True if window focused, False otherwise
    """
    title = window_title or TARGET_WINDOW_TITLE
    
    try:
        windows = gw.getWindowsWithTitle(title)
        if not windows:
            logger.warning(f"Window '{title}' not found")
            return False
        
        window = windows[0]
        try:
            window.activate()
            logger.info(f"Focused window: {title}")
            return True
        except Exception as e:
            logger.warning(f"Could not focus {title}: {e}. Retrying...")
            time.sleep(3)
            try:
                window.activate()
                logger.info(f"Successfully focused window: {title}")
                return True
            except Exception as e2:
                logger.error(f"Still could not focus {title}: {e2}")
                return False
    except Exception as e:
        logger.error(f"Error focusing window {title}: {e}")
        return False


def move_window_to_position(window_title: Optional[str] = None, 
                           x: Optional[int] = None, 
                           y: Optional[int] = None) -> bool:
    """
    Move a window to a specific position
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        x: X coordinate. If None, uses WINDOW_POSITION_X
        y: Y coordinate. If None, uses WINDOW_POSITION_Y
        
    Returns:
        True if window moved, False otherwise
    """
    title = window_title or TARGET_WINDOW_TITLE
    pos_x = x if x is not None else WINDOW_POSITION_X
    pos_y = y if y is not None else WINDOW_POSITION_Y
    
    try:
        time.sleep(0.5)  # Small delay for stability
        windows = gw.getWindowsWithTitle(title)
        if not windows:
            logger.warning(f"Window '{title}' not found")
            return False
        
        window = windows[0]
        window.moveTo(pos_x, pos_y)
        logger.info(f"Moved '{window.title}' to ({pos_x}, {pos_y})")
        return True
    except Exception as e:
        logger.error(f"Error moving window {title}: {e}")
        return False


def move_application_window_top_left(window_title: Optional[str] = None) -> bool:
    """
    Move application window to top-left corner (0, 0)
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        
    Returns:
        True if window moved, False otherwise
    """
    return move_window_to_position(window_title, x=0, y=0)


def get_window_by_title(window_title: str) -> Optional[gw.Window]:
    """
    Get window object by title
    
    Args:
        window_title: Window title to find
        
    Returns:
        Window object or None if not found
    """
    try:
        windows = gw.getWindowsWithTitle(window_title)
        if windows:
            return windows[0]
        return None
    except Exception as e:
        logger.error(f"Error getting window {window_title}: {e}")
        return None


def is_window_visible(window_title: Optional[str] = None) -> bool:
    """
    Check if a window is visible
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        
    Returns:
        True if window is visible, False otherwise
    """
    title = window_title or TARGET_WINDOW_TITLE
    window = get_window_by_title(title)
    return window is not None and window.visible


def maximize_window(window_title: Optional[str] = None) -> bool:
    """
    Maximize a window
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        
    Returns:
        True if window maximized, False otherwise
    """
    title = window_title or TARGET_WINDOW_TITLE
    window = get_window_by_title(title)
    
    if not window:
        logger.warning(f"Window '{title}' not found")
        return False
    
    try:
        window.maximize()
        logger.info(f"Maximized window: {title}")
        return True
    except Exception as e:
        logger.error(f"Error maximizing window {title}: {e}")
        return False


def minimize_window(window_title: Optional[str] = None) -> bool:
    """
    Minimize a window
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        
    Returns:
        True if window minimized, False otherwise
    """
    title = window_title or TARGET_WINDOW_TITLE
    window = get_window_by_title(title)
    
    if not window:
        logger.warning(f"Window '{title}' not found")
        return False
    
    try:
        window.minimize()
        logger.info(f"Minimized window: {title}")
        return True
    except Exception as e:
        logger.error(f"Error minimizing window {title}: {e}")
        return False


def restore_window(window_title: Optional[str] = None) -> bool:
    """
    Restore a window (unminimize/unmaximize)
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        
    Returns:
        True if window restored, False otherwise
    """
    title = window_title or TARGET_WINDOW_TITLE
    window = get_window_by_title(title)
    
    if not window:
        logger.warning(f"Window '{title}' not found")
        return False
    
    try:
        window.restore()
        logger.info(f"Restored window: {title}")
        return True
    except Exception as e:
        logger.error(f"Error restoring window {title}: {e}")
        return False


def get_window_size(window_title: Optional[str] = None) -> Optional[Tuple[int, int]]:
    """
    Get window size
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        
    Returns:
        Tuple of (width, height) or None if window not found
    """
    title = window_title or TARGET_WINDOW_TITLE
    window = get_window_by_title(title)
    
    if not window:
        return None
    
    try:
        return (window.width, window.height)
    except Exception as e:
        logger.error(f"Error getting window size: {e}")
        return None


def get_window_position(window_title: Optional[str] = None) -> Optional[Tuple[int, int]]:
    """
    Get window position
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        
    Returns:
        Tuple of (x, y) or None if window not found
    """
    title = window_title or TARGET_WINDOW_TITLE
    window = get_window_by_title(title)
    
    if not window:
        return None
    
    try:
        return (window.left, window.top)
    except Exception as e:
        logger.error(f"Error getting window position: {e}")
        return None


def resize_window(window_title: Optional[str] = None, 
                 width: Optional[int] = None, 
                 height: Optional[int] = None) -> bool:
    """
    Resize a window
    
    Args:
        window_title: Window title. If None, uses TARGET_WINDOW_TITLE
        width: New width
        height: New height
        
    Returns:
        True if window resized, False otherwise
    """
    title = window_title or TARGET_WINDOW_TITLE
    window = get_window_by_title(title)
    
    if not window:
        logger.warning(f"Window '{title}' not found")
        return False
    
    try:
        if width and height:
            window.resizeTo(width, height)
        elif width:
            window.resizeTo(width, window.height)
        elif height:
            window.resizeTo(window.width, height)
        else:
            logger.warning("No width or height specified")
            return False
        
        logger.info(f"Resized window {title} to {width}x{height}")
        return True
    except Exception as e:
        logger.error(f"Error resizing window {title}: {e}")
        return False
