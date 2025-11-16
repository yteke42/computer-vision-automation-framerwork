"""
Pixel finder utilities
Find pixels by color, coordinates, and patterns
Useful for detecting UI elements by color
"""

import pyautogui
import numpy as np
import cv2
import logging
from typing import Optional, Tuple, List, Dict
from PIL import Image, ImageGrab
from ..vision.screenshot_handler import screenshot_cv

logger = logging.getLogger(__name__)


def get_pixel_color(x: int, y: int) -> Optional[Tuple[int, int, int]]:
    """
    Get RGB color of a pixel at specific coordinates
    
    Args:
        x: X coordinate
        y: Y coordinate
        
    Returns:
        Tuple of (R, G, B) values, or None if error
    """
    try:
        screenshot = pyautogui.screenshot()
        pixel = screenshot.getpixel((x, y))
        return pixel
    except Exception as e:
        logger.error(f"Error getting pixel color at ({x}, {y}): {e}")
        return None


def get_pixel_color_bgr(x: int, y: int) -> Optional[Tuple[int, int, int]]:
    """
    Get BGR color of a pixel at specific coordinates (OpenCV format)
    
    Args:
        x: X coordinate
        y: Y coordinate
        
    Returns:
        Tuple of (B, G, R) values, or None if error
    """
    try:
        screen = screenshot_cv()
        if screen is not None and 0 <= y < screen.shape[0] and 0 <= x < screen.shape[1]:
            bgr = screen[y, x]
            return tuple(bgr)
        return None
    except Exception as e:
        logger.error(f"Error getting BGR pixel color at ({x}, {y}): {e}")
        return None


def find_pixel_by_color(target_color: Tuple[int, int, int], 
                       tolerance: int = 10,
                       region: Optional[Tuple[int, int, int, int]] = None) -> List[Tuple[int, int]]:
    """
    Find all pixels matching a target color within tolerance
    
    Args:
        target_color: Target RGB color (R, G, B)
        tolerance: Color tolerance (0-255)
        region: Optional region to search (x, y, width, height). If None, searches full screen
        
    Returns:
        List of (x, y) coordinates matching the color
    """
    try:
        if region:
            screenshot = pyautogui.screenshot(region=region)
            offset_x, offset_y = region[0], region[1]
        else:
            screenshot = pyautogui.screenshot()
            offset_x, offset_y = 0, 0
        
        img_array = np.array(screenshot)
        matches = []
        
        target_r, target_g, target_b = target_color
        
        # Find pixels within tolerance
        mask = (
            (np.abs(img_array[:, :, 0] - target_r) <= tolerance) &
            (np.abs(img_array[:, :, 1] - target_g) <= tolerance) &
            (np.abs(img_array[:, :, 2] - target_b) <= tolerance)
        )
        
        y_coords, x_coords = np.where(mask)
        
        for y, x in zip(y_coords, x_coords):
            matches.append((x + offset_x, y + offset_y))
        
        logger.debug(f"Found {len(matches)} pixels matching color {target_color}")
        return matches
        
    except Exception as e:
        logger.error(f"Error finding pixels by color: {e}")
        return []


def find_first_pixel_by_color(target_color: Tuple[int, int, int],
                              tolerance: int = 10,
                              region: Optional[Tuple[int, int, int, int]] = None,
                              search_order: str = 'top-left') -> Optional[Tuple[int, int]]:
    """
    Find the first pixel matching a target color
    
    Args:
        target_color: Target RGB color (R, G, B)
        tolerance: Color tolerance (0-255)
        region: Optional region to search
        search_order: Search order ('top-left', 'top-right', 'bottom-left', 'bottom-right', 'center')
        
    Returns:
        (x, y) coordinates of first match, or None if not found
    """
    matches = find_pixel_by_color(target_color, tolerance, region)
    
    if not matches:
        return None
    
    if search_order == 'top-left':
        # Sort by y first, then x
        matches.sort(key=lambda p: (p[1], p[0]))
    elif search_order == 'top-right':
        matches.sort(key=lambda p: (p[1], -p[0]))
    elif search_order == 'bottom-left':
        matches.sort(key=lambda p: (-p[1], p[0]))
    elif search_order == 'bottom-right':
        matches.sort(key=lambda p: (-p[1], -p[0]))
    elif search_order == 'center':
        if region:
            center_x = region[0] + region[2] // 2
            center_y = region[1] + region[3] // 2
        else:
            screen_size = pyautogui.size()
            center_x = screen_size.width // 2
            center_y = screen_size.height // 2
        
        # Find closest to center
        matches.sort(key=lambda p: ((p[0] - center_x)**2 + (p[1] - center_y)**2))
    
    return matches[0] if matches else None


def find_pixel_region_by_color(target_color: Tuple[int, int, int],
                               tolerance: int = 10,
                               min_area: int = 100,
                               region: Optional[Tuple[int, int, int, int]] = None) -> List[Dict]:
    """
    Find regions of pixels matching a color (connected components)
    
    Args:
        target_color: Target RGB color (R, G, B)
        tolerance: Color tolerance
        min_area: Minimum area for a region to be considered
        region: Optional region to search
        
    Returns:
        List of dictionaries with region info:
        {
            'x': int, 'y': int,  # Top-left corner
            'width': int, 'height': int,
            'area': int,
            'center': (x, y)
        }
    """
    try:
        if region:
            screenshot = pyautogui.screenshot(region=region)
            offset_x, offset_y = region[0], region[1]
        else:
            screenshot = pyautogui.screenshot()
            offset_x, offset_y = 0, 0
        
        img_array = np.array(screenshot)
        target_r, target_g, target_b = target_color
        
        # Create binary mask
        mask = (
            (np.abs(img_array[:, :, 0] - target_r) <= tolerance) &
            (np.abs(img_array[:, :, 1] - target_g) <= tolerance) &
            (np.abs(img_array[:, :, 2] - target_b) <= tolerance)
        ).astype(np.uint8) * 255
        
        # Find connected components
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
        
        regions = []
        for i in range(1, num_labels):  # Skip background (label 0)
            area = stats[i, cv2.CC_STAT_AREA]
            if area >= min_area:
                x = stats[i, cv2.CC_STAT_LEFT] + offset_x
                y = stats[i, cv2.CC_STAT_TOP] + offset_y
                width = stats[i, cv2.CC_STAT_WIDTH]
                height = stats[i, cv2.CC_STAT_HEIGHT]
                center_x = int(centroids[i][0]) + offset_x
                center_y = int(centroids[i][1]) + offset_y
                
                regions.append({
                    'x': x,
                    'y': y,
                    'width': width,
                    'height': height,
                    'area': area,
                    'center': (center_x, center_y)
                })
        
        logger.debug(f"Found {len(regions)} color regions")
        return regions
        
    except Exception as e:
        logger.error(f"Error finding pixel regions: {e}")
        return []


def get_average_color(region: Tuple[int, int, int, int]) -> Optional[Tuple[int, int, int]]:
    """
    Get average RGB color of a region
    
    Args:
        region: Region (x, y, width, height)
        
    Returns:
        Average RGB color (R, G, B), or None if error
    """
    try:
        screenshot = pyautogui.screenshot(region=region)
        img_array = np.array(screenshot)
        
        avg_r = int(np.mean(img_array[:, :, 0]))
        avg_g = int(np.mean(img_array[:, :, 1]))
        avg_b = int(np.mean(img_array[:, :, 2]))
        
        return (avg_r, avg_g, avg_b)
    except Exception as e:
        logger.error(f"Error getting average color: {e}")
        return None


def find_pixel_by_color_range(color_range: Dict[str, Tuple[int, int]],
                             region: Optional[Tuple[int, int, int, int]] = None) -> List[Tuple[int, int]]:
    """
    Find pixels within a color range
    
    Args:
        color_range: Dictionary with 'r', 'g', 'b' keys, each with (min, max) tuple
                    Example: {'r': (200, 255), 'g': (0, 50), 'b': (0, 50)}
        region: Optional region to search
        
    Returns:
        List of (x, y) coordinates matching the color range
    """
    try:
        if region:
            screenshot = pyautogui.screenshot(region=region)
            offset_x, offset_y = region[0], region[1]
        else:
            screenshot = pyautogui.screenshot()
            offset_x, offset_y = 0, 0
        
        img_array = np.array(screenshot)
        
        r_min, r_max = color_range.get('r', (0, 255))
        g_min, g_max = color_range.get('g', (0, 255))
        b_min, b_max = color_range.get('b', (0, 255))
        
        # Create mask for color range
        mask = (
            (img_array[:, :, 0] >= r_min) & (img_array[:, :, 0] <= r_max) &
            (img_array[:, :, 1] >= g_min) & (img_array[:, :, 1] <= g_max) &
            (img_array[:, :, 2] >= b_min) & (img_array[:, :, 2] <= b_max)
        )
        
        y_coords, x_coords = np.where(mask)
        matches = [(x + offset_x, y + offset_y) for y, x in zip(y_coords, x_coords)]
        
        logger.debug(f"Found {len(matches)} pixels in color range")
        return matches
        
    except Exception as e:
        logger.error(f"Error finding pixels by color range: {e}")
        return []


def compare_pixel_colors(color1: Tuple[int, int, int], 
                        color2: Tuple[int, int, int],
                        tolerance: int = 10) -> bool:
    """
    Compare two pixel colors within tolerance
    
    Args:
        color1: First RGB color (R, G, B)
        color2: Second RGB color (R, G, B)
        tolerance: Maximum difference allowed per channel
        
    Returns:
        True if colors match within tolerance, False otherwise
    """
    r1, g1, b1 = color1
    r2, g2, b2 = color2
    
    return (
        abs(r1 - r2) <= tolerance and
        abs(g1 - g2) <= tolerance and
        abs(b1 - b2) <= tolerance
    )


def find_pixel_at_relative_position(base_x: int, base_y: int,
                                   offset_x: int, offset_y: int) -> Tuple[int, int]:
    """
    Get pixel position relative to a base position
    
    Args:
        base_x: Base X coordinate
        base_y: Base Y coordinate
        offset_x: X offset
        offset_y: Y offset
        
    Returns:
        (x, y) coordinates of the relative position
    """
    return (base_x + offset_x, base_y + offset_y)


def get_pixel_color_hex(x: int, y: int) -> Optional[str]:
    """
    Get pixel color as hexadecimal string
    
    Args:
        x: X coordinate
        y: Y coordinate
        
    Returns:
        Hex color string (e.g., "#FF0000"), or None if error
    """
    color = get_pixel_color(x, y)
    if color:
        r, g, b = color
        return f"#{r:02X}{g:02X}{b:02X}"
    return None


def find_pixel_by_hex_color(hex_color: str,
                           tolerance: int = 10,
                           region: Optional[Tuple[int, int, int, int]] = None) -> List[Tuple[int, int]]:
    """
    Find pixels matching a hex color
    
    Args:
        hex_color: Hex color string (e.g., "#FF0000" or "FF0000")
        tolerance: Color tolerance
        region: Optional region to search
        
    Returns:
        List of (x, y) coordinates matching the color
    """
    try:
        # Remove # if present
        hex_color = hex_color.lstrip('#')
        
        # Convert hex to RGB
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        
        return find_pixel_by_color((r, g, b), tolerance, region)
    except Exception as e:
        logger.error(f"Error finding pixels by hex color: {e}")
        return []


def get_color_difference(color1: Tuple[int, int, int], 
                        color2: Tuple[int, int, int]) -> float:
    """
    Calculate color difference using Euclidean distance
    
    Args:
        color1: First RGB color (R, G, B)
        color2: Second RGB color (R, G, B)
        
    Returns:
        Color difference (0-441.67, where 0 is identical)
    """
    r1, g1, b1 = color1
    r2, g2, b2 = color2
    
    return np.sqrt((r1 - r2)**2 + (g1 - g2)**2 + (b1 - b2)**2)


def find_pixels_by_similarity(reference_color: Tuple[int, int, int],
                             max_difference: float = 30.0,
                             region: Optional[Tuple[int, int, int, int]] = None) -> List[Tuple[int, int]]:
    """
    Find pixels similar to a reference color using Euclidean distance
    
    Args:
        reference_color: Reference RGB color (R, G, B)
        max_difference: Maximum color difference allowed
        region: Optional region to search
        
    Returns:
        List of (x, y) coordinates of similar pixels
    """
    try:
        if region:
            screenshot = pyautogui.screenshot(region=region)
            offset_x, offset_y = region[0], region[1]
        else:
            screenshot = pyautogui.screenshot()
            offset_x, offset_y = 0, 0
        
        img_array = np.array(screenshot)
        ref_r, ref_g, ref_b = reference_color
        
        # Calculate color differences
        diff = np.sqrt(
            (img_array[:, :, 0] - ref_r)**2 +
            (img_array[:, :, 1] - ref_g)**2 +
            (img_array[:, :, 2] - ref_b)**2
        )
        
        # Find pixels within max difference
        mask = diff <= max_difference
        y_coords, x_coords = np.where(mask)
        
        matches = [(x + offset_x, y + offset_y) for y, x in zip(y_coords, x_coords)]
        
        logger.debug(f"Found {len(matches)} pixels similar to reference color")
        return matches
        
    except Exception as e:
        logger.error(f"Error finding pixels by similarity: {e}")
        return []


def pixel_color_inspector(update_interval: float = 0.05) -> None:
    """
    Interactive pixel color inspector
    Move mouse to see pixel colors in real-time
    
    Args:
        update_interval: Update interval in seconds
        
    Usage:
        Press Ctrl+C to stop
    """
    import time
    
    print("Pixel Color Inspector")
    print("Move your mouse to the desired position.")
    print("Reading starts in 1 second...")
    time.sleep(1)
    print("Press Ctrl+C to stop.\n")
    
    try:
        while True:
            x, y = pyautogui.position()
            try:
                color = get_pixel_color(x, y)
                if color:
                    r, g, b = color
                    hex_color = get_pixel_color_hex(x, y)
                    print(f"X: {x:4d}, Y: {y:4d}, RGB: ({r:3d}, {g:3d}, {b:3d}), Hex: {hex_color}", end="\r")
            except Exception as e:
                print(f"X: {x:4d}, Y: {y:4d}, Color: ERROR ({e})", end="\r")
            time.sleep(update_interval)
    except KeyboardInterrupt:
        print("\nStopped.")


def record_pixel_colors(positions: List[Tuple[int, int]]) -> List[Tuple[int, int, int]]:
    """
    Record pixel colors at multiple positions
    
    Args:
        positions: List of (x, y) coordinates
        
    Returns:
        List of RGB colors corresponding to each position
    """
    colors = []
    for x, y in positions:
        color = get_pixel_color(x, y)
        if color:
            colors.append(color)
            logger.debug(f"Position ({x}, {y}): RGB{color}")
        else:
            colors.append((0, 0, 0))  # Default to black if error
            logger.warning(f"Could not get color at ({x}, {y})")
    
    return colors


def compare_pixel_colors_at_positions(positions: List[Tuple[int, int]],
                                     reference_colors: List[Tuple[int, int, int]],
                                     tolerance: int = 10) -> List[bool]:
    """
    Compare pixel colors at positions with reference colors
    
    Args:
        positions: List of (x, y) coordinates
        reference_colors: List of reference RGB colors
        tolerance: Color tolerance
        
    Returns:
        List of booleans indicating if each position matches its reference
    """
    if len(positions) != len(reference_colors):
        logger.error("Positions and reference colors must have same length")
        return []
    
    matches = []
    for (x, y), ref_color in zip(positions, reference_colors):
        current_color = get_pixel_color(x, y)
        if current_color:
            match = compare_pixel_colors(current_color, ref_color, tolerance)
            matches.append(match)
        else:
            matches.append(False)
    
    return matches

