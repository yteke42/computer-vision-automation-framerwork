"""
Screenshot capture and processing
Handles screen capture and image conversion
"""

import cv2
import numpy as np
from PIL import ImageGrab
import pyautogui

def screenshot_cv() -> np.ndarray:
    """
    Capture screenshot and convert to OpenCV format (BGR)
    
    Returns:
        Screenshot as BGR numpy array
    """
    img = ImageGrab.grab()
    img_np = np.array(img)
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    return img_bgr

def screenshot(region: tuple = None):
    """
    Capture screenshot using PyAutoGUI
    
    Args:
        region: Optional region to capture (x, y, width, height)
        
    Returns:
        PIL Image object
    """
    if region:
        return pyautogui.screenshot(region=region)
    return pyautogui.screenshot()

def screenshot_region(region: tuple) -> np.ndarray:
    """
    Capture a specific screen region and convert to OpenCV format
    
    Args:
        region: Region to capture (x, y, width, height)
        
    Returns:
        Screenshot region as BGR numpy array
    """
    img = ImageGrab.grab(bbox=region)
    img_np = np.array(img)
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    return img_bgr
