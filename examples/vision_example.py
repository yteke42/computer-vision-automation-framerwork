"""
Vision components example
Examples of using computer vision features (template matching, OCR, screenshots)
"""

import sys
import os
import time

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.vision import template_matcher, screenshot_handler, ocr_engine, image_processor
from src.utils import pixel_finder
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def example_screenshot():
    """Example: Take a screenshot"""
    logger.info("Example: Taking a screenshot")
    
    # Take full screen screenshot
    screenshot = screenshot_handler.screenshot()
    logger.info(f"Screenshot taken: {screenshot.size if screenshot else 'Failed'}")
    
    # Take screenshot of a specific region (x, y, width, height)
    region = screenshot_handler.screenshot_region(100, 100, 200, 200)
    logger.info(f"Region screenshot taken: {region.size if region else 'Failed'}")
    
    # Take screenshot in OpenCV format (BGR)
    screen_cv = screenshot_handler.screenshot_cv()
    if screen_cv is not None:
        logger.info(f"OpenCV screenshot shape: {screen_cv.shape}")
    
    return screenshot

def example_template_matching():
    """Example: Template matching"""
    logger.info("Example: Template matching")
    
    # Load a template
    template_name = "example_template.png"  # Replace with your template name
    template = template_matcher.load_template(template_name)
    
    if template is None:
        logger.warning(f"Template {template_name} not found. Skipping template matching example.")
        return False
    
    # Match template on screen
    found, confidence, position = template_matcher.match_template(
        template_name,
        threshold=0.7
    )
    
    if found:
        logger.info(f"✓ Template found at {position} with confidence {confidence:.2f}")
    else:
        logger.info(f"✗ Template not found (confidence: {confidence:.2f})")
    
    # Find template position with timeout
    position = template_matcher.find_template_position(
        template_name,
        threshold=0.7,
        timeout=10
    )
    
    if position:
        logger.info(f"✓ Template position: {position}")
    else:
        logger.info("✗ Template not found within timeout")
    
    return found

def example_ocr():
    """Example: OCR text extraction"""
    logger.info("Example: OCR text extraction")
    
    # Read text from a region
    region = (100, 100, 200, 50)  # x, y, width, height
    text = ocr_engine.read_text_from_region(region)
    logger.info(f"Extracted text: '{text}'")
    
    # Extract number from region
    number = ocr_engine.extract_number_from_region(region)
    logger.info(f"Extracted number: {number}")
    
    # Extract progress from region
    progress = ocr_engine.extract_progress_from_region(region)
    logger.info(f"Extracted progress: {progress}%")
    
    return text

def example_image_processing():
    """Example: Image processing"""
    logger.info("Example: Image processing")
    
    # Take a screenshot
    screenshot = screenshot_handler.screenshot_cv()
    if screenshot is None:
        logger.warning("Could not take screenshot. Skipping image processing example.")
        return
    
    # Preprocess for OCR
    processed = image_processor.preprocess_for_ocr(screenshot)
    logger.info(f"Preprocessed image shape: {processed.shape}")
    
    # Apply threshold
    threshold = image_processor.apply_threshold(processed)
    logger.info(f"Threshold applied: {threshold.shape}")
    
    # Resize image
    resized = image_processor.resize_image(screenshot, width=800, height=600)
    logger.info(f"Resized image shape: {resized.shape}")
    
    # Enhance contrast
    enhanced = image_processor.enhance_contrast(screenshot)
    logger.info(f"Enhanced contrast: {enhanced.shape}")

def example_pixel_finder():
    """Example: Pixel finding utilities"""
    logger.info("Example: Pixel finding")
    
    # Get pixel color at specific coordinates
    x, y = 100, 100
    color = pixel_finder.get_pixel_color(x, y)
    logger.info(f"Pixel color at ({x}, {y}): RGB{color}")
    
    # Get pixel color as hex
    hex_color = pixel_finder.get_pixel_color_hex(x, y)
    logger.info(f"Pixel color (hex): {hex_color}")
    
    # Find pixels by color
    target_color = (255, 0, 0)  # Red
    matches = pixel_finder.find_pixel_by_color(target_color, tolerance=10)
    logger.info(f"Found {len(matches)} pixels matching color {target_color}")
    
    # Find first pixel by color
    first_match = pixel_finder.find_first_pixel_by_color(
        target_color,
        tolerance=10,
        search_order='top-left'
    )
    if first_match:
        logger.info(f"First match at: {first_match}")
    
    # Interactive pixel inspector (commented out - requires user interaction)
    # logger.info("Starting pixel color inspector...")
    # logger.info("Move your mouse to see pixel colors. Press Ctrl+C to stop.")
    # pixel_finder.pixel_color_inspector()

if __name__ == "__main__":
    print("=" * 60)
    print("Vision Components Examples")
    print("=" * 60)
    print()
    
    # Example 1: Screenshots
    print("1. Screenshot examples...")
    example_screenshot()
    print()
    
    # Example 2: Template matching
    print("2. Template matching examples...")
    example_template_matching()
    print()
    
    # Example 3: OCR
    print("3. OCR examples...")
    example_ocr()
    print()
    
    # Example 4: Image processing
    print("4. Image processing examples...")
    example_image_processing()
    print()
    
    # Example 5: Pixel finder
    print("5. Pixel finder examples...")
    example_pixel_finder()
    print()
    
    print("=" * 60)
    print("Vision examples completed!")
    print("=" * 60)
    print()
    print("Note: Some examples may require:")
    print("  - Template images in templates/ folder")
    print("  - Application window visible on screen")
    print("  - Proper screen resolution")

