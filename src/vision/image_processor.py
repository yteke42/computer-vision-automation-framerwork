"""
Image processing utilities
Preprocessing, thresholding, and image manipulation
"""

import cv2
import numpy as np
from typing import Tuple, Optional

def preprocess_for_ocr(image: np.ndarray, 
                       resize_factor: float = 2.0,
                       use_otsu: bool = True) -> np.ndarray:
    """
    Preprocess image for better OCR accuracy
    
    Args:
        image: Input image (BGR or grayscale)
        resize_factor: Factor to resize image (2.0 = double size)
        use_otsu: Whether to use Otsu thresholding
        
    Returns:
        Preprocessed grayscale image
    """
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Resize for better OCR accuracy
    if resize_factor != 1.0:
        gray = cv2.resize(gray, None, fx=resize_factor, fy=resize_factor, 
                         interpolation=cv2.INTER_CUBIC)
    
    # Apply thresholding
    if use_otsu:
        _, processed = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:
        _, processed = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    
    return processed

def apply_threshold(image: np.ndarray, 
                   method: str = 'otsu',
                   threshold_value: int = 127) -> np.ndarray:
    """
    Apply thresholding to image
    
    Args:
        image: Input grayscale image
        method: Thresholding method ('otsu', 'binary', 'adaptive')
        threshold_value: Threshold value for binary method
        
    Returns:
        Thresholded image
    """
    if method == 'otsu':
        _, thresh = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    elif method == 'binary':
        _, thresh = cv2.threshold(image, threshold_value, 255, cv2.THRESH_BINARY)
    elif method == 'adaptive':
        thresh = cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                      cv2.THRESH_BINARY, 11, 2)
    else:
        raise ValueError(f"Unknown thresholding method: {method}")
    
    return thresh

def resize_image(image: np.ndarray, 
                scale_factor: Optional[float] = None,
                target_size: Optional[Tuple[int, int]] = None) -> np.ndarray:
    """
    Resize image
    
    Args:
        image: Input image
        scale_factor: Scale factor (e.g., 2.0 for double size)
        target_size: Target size as (width, height)
        
    Returns:
        Resized image
    """
    if scale_factor:
        return cv2.resize(image, None, fx=scale_factor, fy=scale_factor, 
                         interpolation=cv2.INTER_CUBIC)
    elif target_size:
        return cv2.resize(image, target_size, interpolation=cv2.INTER_CUBIC)
    else:
        return image

def convert_bgra_to_bgr(image: np.ndarray) -> np.ndarray:
    """
    Convert BGRA image to BGR (remove alpha channel)
    
    Args:
        image: Input BGRA image
        
    Returns:
        BGR image
    """
    if len(image.shape) == 3 and image.shape[2] == 4:
        return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
    return image

def enhance_contrast(image: np.ndarray, alpha: float = 1.5, beta: int = 0) -> np.ndarray:
    """
    Enhance image contrast
    
    Args:
        image: Input image
        alpha: Contrast control (1.0 = no change, >1.0 = more contrast)
        beta: Brightness control (0 = no change)
        
    Returns:
        Enhanced image
    """
    return cv2.convertScaleAbs(image, alpha=alpha, beta=beta)

def apply_gaussian_blur(image: np.ndarray, kernel_size: Tuple[int, int] = (5, 5)) -> np.ndarray:
    """
    Apply Gaussian blur to reduce noise
    
    Args:
        image: Input image
        kernel_size: Blur kernel size (width, height)
        
    Returns:
        Blurred image
    """
    return cv2.GaussianBlur(image, kernel_size, 0)

def apply_morphological_operations(image: np.ndarray, 
                                  operation: str = 'closing',
                                  kernel_size: Tuple[int, int] = (3, 3)) -> np.ndarray:
    """
    Apply morphological operations (erosion, dilation, etc.)
    
    Args:
        image: Input binary image
        operation: Operation type ('closing', 'opening', 'erosion', 'dilation')
        kernel_size: Kernel size (width, height)
        
    Returns:
        Processed image
    """
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, kernel_size)
    
    if operation == 'closing':
        return cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
    elif operation == 'opening':
        return cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)
    elif operation == 'erosion':
        return cv2.erode(image, kernel, iterations=1)
    elif operation == 'dilation':
        return cv2.dilate(image, kernel, iterations=1)
    else:
        raise ValueError(f"Unknown morphological operation: {operation}")
