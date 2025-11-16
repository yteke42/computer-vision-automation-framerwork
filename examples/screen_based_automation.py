"""
Screen-based automation examples
Examples of automating tasks based on what's detected on screen
"""

import sys
import os
import time

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.vision import template_matcher, screenshot_handler, ocr_engine
from src.automation import ui_interaction, window_manager
from src.utils import pixel_finder
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def example_click_when_template_appears():
    """
    Example: Click a button when a template is detected on screen
    Common use case: Click "Start" button when it appears
    """
    logger.info("Example: Click when template appears")
    
    template_name = "start_button.png"  # Replace with your template name
    max_wait_time = 30  # Maximum time to wait in seconds
    click_delay = 1.0  # Delay after clicking
    
    logger.info(f"Waiting for template '{template_name}' to appear...")
    logger.info(f"Will wait up to {max_wait_time} seconds")
    
    # Wait for template to appear and get its position
    position = template_matcher.find_template_position(
        template_name,
        threshold=0.7,
        timeout=max_wait_time
    )
    
    if position:
        x, y = position
        logger.info(f"✓ Template found at ({x}, {y})")
        logger.info("Clicking on template...")
        
        # Click at the template position
        ui_interaction.click_at_position(x, y)
        time.sleep(click_delay)
        
        logger.info("✓ Clicked successfully")
        return True
    else:
        logger.warning("✗ Template not found within timeout")
        return False

def example_click_template_with_retry():
    """
    Example: Click a template with automatic retry
    Useful when button might appear/disappear
    """
    logger.info("Example: Click template with retry")
    
    template_name = "confirm_button.png"
    max_attempts = 5
    retry_delay = 2.0
    
    for attempt in range(1, max_attempts + 1):
        logger.info(f"Attempt {attempt}/{max_attempts}: Looking for template...")
        
        # Try to find and click template
        found, confidence, position = template_matcher.match_template(
            template_name,
            threshold=0.7
        )
        
        if found and position:
            x, y = position
            logger.info(f"✓ Template found at ({x}, {y}) with confidence {confidence:.2f}")
            logger.info("Clicking...")
            
            ui_interaction.click_at_position(x, y)
            time.sleep(1)
            
            logger.info("✓ Clicked successfully")
            return True
        else:
            logger.info(f"Template not found. Retrying in {retry_delay} seconds...")
            time.sleep(retry_delay)
    
    logger.warning("✗ Template not found after all attempts")
    return False

def example_wait_for_text_then_click():
    """
    Example: Wait for specific text to appear, then click nearby
    Common use case: Wait for "Ready" text, then click "Start"
    """
    logger.info("Example: Wait for text then click")
    
    # Region to check for text (x, y, width, height)
    text_region = (100, 100, 400, 50)
    target_text = "Ready"  # Text to look for
    click_position = (300, 200)  # Position to click when text appears
    max_wait_time = 30
    
    logger.info(f"Waiting for text '{target_text}' to appear in region {text_region}...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait_time:
        # Check for text in region
        extracted_text = ocr_engine.read_text_from_region(text_region)
        
        if target_text.lower() in extracted_text.lower():
            logger.info(f"✓ Text '{target_text}' found: '{extracted_text}'")
            logger.info(f"Clicking at position {click_position}...")
            
            ui_interaction.click_at_position(click_position[0], click_position[1])
            time.sleep(1)
            
            logger.info("✓ Clicked successfully")
            return True
        
        time.sleep(0.5)  # Check every 0.5 seconds
    
    logger.warning("✗ Text not found within timeout")
    return False

def example_detect_progress_then_continue():
    """
    Example: Monitor progress and take action when progress reaches certain value
    Common use case: Wait for progress to reach 50%, then click "Continue"
    """
    logger.info("Example: Detect progress then continue")
    
    # Region where progress is displayed
    progress_region = (500, 100, 200, 50)
    target_progress = 50  # Progress percentage to wait for
    continue_button_position = (600, 300)
    max_wait_time = 60
    
    logger.info(f"Waiting for progress to reach {target_progress}%...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait_time:
        # Extract progress from screen
        current_progress = ocr_engine.extract_progress_from_region(progress_region)
        
        if current_progress is not None:
            logger.info(f"Current progress: {current_progress}%")
            
            if current_progress >= target_progress:
                logger.info(f"✓ Progress reached {target_progress}%")
                logger.info("Clicking continue button...")
                
                ui_interaction.click_at_position(
                    continue_button_position[0],
                    continue_button_position[1]
                )
                time.sleep(1)
                
                logger.info("✓ Action completed")
                return True
        
        time.sleep(1)  # Check every second
    
    logger.warning("✗ Progress target not reached within timeout")
    return False

def example_click_when_color_detected():
    """
    Example: Click when a specific color is detected at a position
    Common use case: Click when button turns green (ready state)
    """
    logger.info("Example: Click when color detected")
    
    # Position to check for color
    check_position = (500, 300)
    target_color = (0, 255, 0)  # Green color (RGB)
    color_tolerance = 20
    click_position = (500, 300)  # Where to click
    max_wait_time = 30
    
    logger.info(f"Waiting for color {target_color} at position {check_position}...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait_time:
        # Get pixel color at position
        current_color = pixel_finder.get_pixel_color(
            check_position[0],
            check_position[1]
        )
        
        if current_color:
            # Check if color matches (within tolerance)
            color_match = pixel_finder.compare_pixel_colors(
                current_color,
                target_color,
                tolerance=color_tolerance
            )
            
            if color_match:
                logger.info(f"✓ Target color detected: RGB{current_color}")
                logger.info("Clicking...")
                
                ui_interaction.click_at_position(
                    click_position[0],
                    click_position[1]
                )
                time.sleep(1)
                
                logger.info("✓ Clicked successfully")
                return True
        
        time.sleep(0.5)  # Check every 0.5 seconds
    
    logger.warning("✗ Target color not detected within timeout")
    return False

def example_fill_form_when_page_loads():
    """
    Example: Wait for form to load, then fill it automatically
    Common use case: Wait for login form, then enter credentials
    """
    logger.info("Example: Fill form when page loads")
    
    # Template to detect (form loaded indicator)
    form_template = "login_form.png"
    form_data = {
        "username": "example_user",
        "password": "example_pass",
        "email": "user@example.com"
    }
    max_wait_time = 30
    
    logger.info("Waiting for form to load...")
    
    # Wait for form template to appear
    position = template_matcher.find_template_position(
        form_template,
        threshold=0.7,
        timeout=max_wait_time
    )
    
    if position:
        logger.info("✓ Form loaded")
        logger.info("Filling form fields...")
        
        # Fill form fields
        from src.automation import form_handler
        
        for field_name, value in form_data.items():
            logger.info(f"  Filling {field_name}...")
            # In real usage, you would map field names to screen positions
            # or use form detection to find fields automatically
            time.sleep(0.5)
        
        logger.info("✓ Form filled")
        
        # Submit form
        logger.info("Submitting form...")
        form_handler.submit_form()
        time.sleep(1)
        
        logger.info("✓ Form submitted")
        return True
    else:
        logger.warning("✗ Form not loaded within timeout")
        return False

def example_handle_popup_when_appears():
    """
    Example: Automatically handle popups when they appear
    Common use case: Dismiss error dialogs, accept terms, etc.
    """
    logger.info("Example: Handle popup when appears")
    
    # Template for popup detection
    popup_template = "error_dialog.png"
    dismiss_button_position = (400, 350)
    check_interval = 2.0  # Check every 2 seconds
    max_checks = 30  # Check for up to 60 seconds
    
    logger.info("Monitoring for popups...")
    
    for check in range(max_checks):
        # Check if popup is visible
        found, confidence, position = template_matcher.match_template(
            popup_template,
            threshold=0.7
        )
        
        if found:
            logger.info(f"✓ Popup detected (confidence: {confidence:.2f})")
            logger.info("Dismissing popup...")
            
            # Click dismiss button
            ui_interaction.click_at_position(
                dismiss_button_position[0],
                dismiss_button_position[1]
            )
            time.sleep(1)
            
            logger.info("✓ Popup dismissed")
            return True
        
        time.sleep(check_interval)
    
    logger.info("No popup detected")
    return False

def example_automated_workflow():
    """
    Example: Complete automated workflow with multiple detections
    Demonstrates a real-world scenario with multiple steps
    """
    logger.info("Example: Automated workflow")
    logger.info("=" * 60)
    
    # Step 1: Wait for application to start
    logger.info("\n[Step 1] Waiting for application to start...")
    app_template = "app_loaded.png"
    position = template_matcher.find_template_position(
        app_template,
        threshold=0.7,
        timeout=30
    )
    
    if not position:
        logger.error("Application did not start")
        return False
    
    logger.info("✓ Application started")
    time.sleep(1)
    
    # Step 2: Click start button when it appears
    logger.info("\n[Step 2] Waiting for start button...")
    start_button = "start_button.png"
    start_pos = template_matcher.find_template_position(
        start_button,
        threshold=0.7,
        timeout=10
    )
    
    if start_pos:
        logger.info("✓ Start button found")
        ui_interaction.click_at_position(start_pos[0], start_pos[1])
        time.sleep(2)
        logger.info("✓ Start button clicked")
    else:
        logger.warning("Start button not found")
        return False
    
    # Step 3: Monitor progress and wait for completion
    logger.info("\n[Step 3] Monitoring progress...")
    progress_region = (500, 100, 200, 50)
    
    for _ in range(60):  # Monitor for up to 60 seconds
        progress = ocr_engine.extract_progress_from_region(progress_region)
        if progress is not None:
            logger.info(f"Progress: {progress}%")
            if progress >= 100:
                logger.info("✓ Progress completed")
                break
        time.sleep(1)
    
    # Step 4: Handle completion dialog
    logger.info("\n[Step 4] Handling completion...")
    completion_template = "completed.png"
    completion_pos = template_matcher.find_template_position(
        completion_template,
        threshold=0.7,
        timeout=10
    )
    
    if completion_pos:
        logger.info("✓ Completion detected")
        # Click OK or Continue button
        ok_button_pos = (completion_pos[0] + 100, completion_pos[1] + 50)
        ui_interaction.click_at_position(ok_button_pos[0], ok_button_pos[1])
        time.sleep(1)
        logger.info("✓ Workflow completed")
        return True
    else:
        logger.warning("Completion not detected")
        return False

def example_conditional_automation():
    """
    Example: Take different actions based on what's detected
    Common use case: Different buttons for different states
    """
    logger.info("Example: Conditional automation")
    
    # Check for different states and take appropriate action
    states = [
        ("ready_state.png", (400, 300), "Ready state detected - clicking start"),
        ("error_state.png", (400, 350), "Error state detected - clicking retry"),
        ("waiting_state.png", None, "Waiting state - no action needed"),
    ]
    
    logger.info("Checking current state...")
    
    for template_name, click_position, message in states:
        found, confidence, position = template_matcher.match_template(
            template_name,
            threshold=0.7
        )
        
        if found:
            logger.info(f"✓ {message}")
            
            if click_position:
                logger.info(f"Clicking at {click_position}...")
                ui_interaction.click_at_position(
                    click_position[0],
                    click_position[1]
                )
                time.sleep(1)
                logger.info("✓ Action completed")
            
            return True
    
    logger.info("No known state detected")
    return False

def example_continuous_monitoring():
    """
    Example: Continuously monitor screen and take actions
    Common use case: Watch for errors, popups, or status changes
    """
    logger.info("Example: Continuous monitoring")
    logger.info("Monitoring screen for 30 seconds...")
    logger.info("Press Ctrl+C to stop early")
    
    monitoring_duration = 30
    check_interval = 1.0
    start_time = time.time()
    
    try:
        while time.time() - start_time < monitoring_duration:
            # Check for various conditions
            
            # 1. Check for error popup
            error_template = "error.png"
            found, _, _ = template_matcher.match_template(error_template, threshold=0.7)
            if found:
                logger.warning("Error detected! Handling...")
                # Handle error
                time.sleep(1)
            
            # 2. Check for success message
            success_template = "success.png"
            found, _, _ = template_matcher.match_template(success_template, threshold=0.7)
            if found:
                logger.info("Success detected!")
                time.sleep(1)
            
            # 3. Check pixel color at specific position
            status_color = pixel_finder.get_pixel_color(100, 100)
            if status_color == (0, 255, 0):  # Green
                logger.info("Status: Ready (green)")
            elif status_color == (255, 0, 0):  # Red
                logger.warning("Status: Error (red)")
            
            time.sleep(check_interval)
        
        logger.info("Monitoring completed")
        return True
    
    except KeyboardInterrupt:
        logger.info("Monitoring stopped by user")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Screen-Based Automation Examples")
    print("=" * 60)
    print()
    print("These examples demonstrate automating tasks based on")
    print("what's detected on the screen using:")
    print("  - Template matching")
    print("  - OCR text detection")
    print("  - Pixel color detection")
    print("  - Combined detection methods")
    print()
    print("WARNING: These examples will interact with your system!")
    print("Make sure you have test applications ready if needed.")
    print()
    
    examples = [
        ("Click when template appears", example_click_when_template_appears),
        ("Click template with retry", example_click_template_with_retry),
        ("Wait for text then click", example_wait_for_text_then_click),
        ("Detect progress then continue", example_detect_progress_then_continue),
        ("Click when color detected", example_click_when_color_detected),
        ("Fill form when page loads", example_fill_form_when_page_loads),
        ("Handle popup when appears", example_handle_popup_when_appears),
        ("Automated workflow", example_automated_workflow),
        ("Conditional automation", example_conditional_automation),
        ("Continuous monitoring", example_continuous_monitoring),
    ]
    
    print("Available examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    print("  0. Run all examples")
    print()
    
    try:
        choice = input("Select example (0-{}): ".format(len(examples)))).strip()
        
        if choice == "0":
            # Run all examples
            print("\nRunning all examples...")
            for name, func in examples:
                print(f"\n{'=' * 60}")
                print(f"Running: {name}")
                print('=' * 60)
                try:
                    func()
                except Exception as e:
                    logger.error(f"Error in {name}: {e}")
                time.sleep(2)
        else:
            # Run selected example
            idx = int(choice) - 1
            if 0 <= idx < len(examples):
                name, func = examples[idx]
                print(f"\nRunning: {name}")
                print('=' * 60)
                func()
            else:
                print("Invalid choice")
    
    except KeyboardInterrupt:
        print("\nExamples cancelled by user")
    except ValueError:
        print("Invalid input")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
    print()
    print("Note: To use these examples with your own templates:")
    print("  1. Place template images in templates/ folder")
    print("  2. Update template names in the code")
    print("  3. Adjust coordinates for your screen resolution")
    print("  4. Customize detection thresholds as needed")

