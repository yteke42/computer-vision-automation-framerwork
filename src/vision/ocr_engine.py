"""
OCR engine using Tesseract
Extracts text from screen regions
"""

import cv2
import numpy as np
import pyautogui
import pytesseract
import os
from typing import Optional, Tuple

# Download and install the Teserract via its github repository "https://github.com/tesseract-ocr/tesseract"
# Configure Tesseract path (can be overridden via environment variable)
TESSERACT_CMD = os.getenv('TESSERACT_CMD', r"C:\Program Files\Tesseract-OCR\tesseract.exe")
pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

def read_text_from_region(region: Tuple[int, int, int, int], 
                         char_whitelist: Optional[str] = None,
                         psm_mode: int = 8) -> str:
    """
    Read text from a specific screen region using OCR
    
    Args:
        region: Tuple (x, y, width, height) - coordinates and size of region to capture
        char_whitelist: Optional string of allowed characters (e.g., '0123456789')
        psm_mode: Tesseract PSM mode (8 = single word, 7 = single text line, etc.)
        
    Returns:
        str: The text found in the region, empty string if failed
    """
    try:
        screenshot = pyautogui.screenshot(region=region)

        # Convert to OpenCV format
        img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Resize for better OCR accuracy
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        
        # Apply Otsu thresholding for better text recognition
        _, thresh_otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # Configure Tesseract
        config = f'--psm {psm_mode}'
        if char_whitelist:
            config += f' -c tessedit_char_whitelist={char_whitelist}'
        
        # Extract text
        text = pytesseract.image_to_string(thresh_otsu, config=config)
        return text.strip()
    except Exception as e:
        print(f"[ERROR] OCR failed: {e}")
        return ""

def extract_number_from_region(region: Tuple[int, int, int, int]) -> Optional[int]:
    """
    Extract a number from a specific screen region using OCR
    
    Args:
        region: Tuple (x, y, width, height) - coordinates and size of region to capture
        
    Returns:
        Extracted number as integer, None if extraction failed
    """
    text = read_text_from_region(region, char_whitelist='0123456789', psm_mode=8)
    
    if not text:
        print("Error: Could not extract text from region. Please make sure the region is correct and visible.")
        return None
    
    try:
        number = int(text)
        print(f"Extracted number: {number}")
        return number
    except ValueError:
        print(f"Error: Extracted text '{text}' is not a valid number.")
        return None

# You can configure these coordinates to your app's UI
def extract_progress_from_region(region: Tuple[int, int, int, int] = (1089, 59, 17, 13)) -> Optional[int]:
    """
    Extract progress value from a specific screen region
    
    Args:
        region: Tuple (x, y, width, height) - coordinates and size of region to capture
                Default region can be configured based on your application
        
    Returns:
        Progress value as integer (0-100), None if extraction failed
    """
    progress = extract_number_from_region(region)
    
    if progress is not None:
        # Validate progress range (0-100)
        if progress < 0:
            progress = 0
        elif progress > 100:
            # Handle cases where OCR might read incorrectly
            if progress > 1000:
                # Likely OCR error, try to correct
                progress = progress // 10
            if progress > 100:
                print(f"[WARN] Progress value {progress} exceeds 100, capping at 100")
                progress = 100
    
    return progress

def extract_text_from_region(region: Tuple[int, int, int, int], 
                            psm_mode: int = 7) -> str:
    """
    Extract general text from a specific screen region
    
    Args:
        region: Tuple (x, y, width, height) - coordinates and size of region to capture
        psm_mode: Tesseract PSM mode (7 = single text line, 6 = single block, etc.)
        
    Returns:
        Extracted text string
    """
    return read_text_from_region(region, char_whitelist=None, psm_mode=psm_mode)
