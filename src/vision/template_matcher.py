"""
Template matching using OpenCV
Detects UI elements by matching template images
"""

import cv2
import numpy as np
import os
import time
from typing import Tuple, Optional
from PIL import ImageGrab

# Get templates directory path
TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'templates')

def load_template(name: str) -> np.ndarray:
    """
    Load a template image from the templates directory
    
    Args:
        name: Template filename (e.g., 'button.png')
        
    Returns:
        Template image as numpy array
        
    Raises:
        FileNotFoundError: If template file doesn't exist
    """
    path = os.path.join(TEMPLATES_DIR, name)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Template not found: {path}")
    return cv2.imread(path, cv2.IMREAD_UNCHANGED)

def match_template(template_name: str, threshold: float = 0.7, region: Optional[Tuple[int, int, int, int]] = None) -> Tuple[bool, float, Tuple[int, int]]:
    """
    Match a template against the current screen
    
    Args:
        template_name: Name of template file to match
        threshold: Minimum confidence score (0.0-1.0)
        region: Optional region to search (x, y, width, height). If None, searches full screen
        
    Returns:
        Tuple of (found, confidence_score, location)
        - found: True if match found above threshold
        - confidence_score: Match confidence (0.0-1.0)
        - location: (x, y) coordinates of match location
    """
    try:
        template = load_template(template_name)
    except FileNotFoundError as e:
        print(f"[WARN] {e}")
        return False, 0.0, (0, 0)
    
    if template is None:
        print(f"[WARN] Could not load template: {template_name}")
        return False, 0.0, (0, 0)
    
    # Get screenshot (full screen or region)
    if region is None:
        from src.vision.screenshot_handler import screenshot_cv
        screen = screenshot_cv()
    else:
        screen = np.array(ImageGrab.grab(bbox=region))
    
    # Convert template if it has alpha channel
    if len(template.shape) == 3 and template.shape[2] == 4:
        template = cv2.cvtColor(template, cv2.COLOR_BGRA2BGR)
    
    # Perform template matching
    res = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
    
    return max_val >= threshold, max_val, max_loc

def find_template_position(template_name: str, threshold: float = 0.7, region: Optional[Tuple[int, int, int, int]] = None, timeout: int = 30) -> Optional[Tuple[int, int]]:
    """
    Find the center position of a template on screen
    
    Args:
        template_name: Name of template file to find
        threshold: Minimum confidence score (0.0-1.0)
        region: Optional region to search (x, y, width, height)
        timeout: Maximum time to wait (seconds)
        
    Returns:
        Center coordinates (x, y) if found, None otherwise
    """
    start_time = time.time()
    
    try:
        template = load_template(template_name)
    except FileNotFoundError as e:
        print(f"[WARN] {e}")
        return None
    
    if template is None:
        print(f"[WARN] Could not load template: {template_name}")
        return None
    
    # Check for timeout before taking screenshot
    if time.time() - start_time > timeout:
        print(f"[ERROR] Timeout: Could not load template {template_name} within {timeout} seconds.")
        return None
    
    # Get screenshot
    if region is None:
        from src.vision.screenshot_handler import screenshot_cv
        screen = screenshot_cv()
    else:
        screen = np.array(ImageGrab.grab(bbox=region))
    
    if screen is None:
        return None
        
    # Check for timeout before processing image
    if time.time() - start_time > timeout:
        print(f"[ERROR] Timeout: Could not process {template_name} within {timeout} seconds.")
        return None
        
    # Convert template if it has alpha channel
    if len(template.shape) == 3 and template.shape[2] == 4:
        template = cv2.cvtColor(template, cv2.COLOR_BGRA2BGR)
    
    # Perform template matching
    res = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
    
    if max_val >= threshold:
        h, w = template.shape[:2]
        center_x = max_loc[0] + w // 2
        center_y = max_loc[1] + h // 2
        return (center_x, center_y)
    
    return None
