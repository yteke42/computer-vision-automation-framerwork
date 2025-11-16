"""
Form handling automation
Automated form filling and submission
Configurable for any desktop application
"""

import time
import logging
from typing import Optional, Dict, List, Tuple
from .ui_interaction import click_at_position, write, press, press_template

logger = logging.getLogger(__name__)


def fill_form_field(field_name: str, value: str, 
                   field_position: Optional[Tuple[int, int]] = None,
                   use_template: Optional[str] = None) -> bool:
    """
    Fill a form field with a value
    
    Args:
        field_name: Name/identifier of the field
        value: Value to enter
        field_position: Optional (x, y) coordinates for the field
        use_template: Optional template image to find the field
        
    Returns:
        True if field filled successfully, False otherwise
    """
    try:
        # Find field if using template
        if use_template:
            from ..vision.template_matcher import find_template_position
            position = find_template_position(use_template, threshold=0.7)
            if not position:
                logger.warning(f"Could not find field {field_name} using template {use_template}")
                return False
            field_position = position
        
        # Click field
        if field_position:
            click_at_position(field_position[0], field_position[1], duration=0.5)
        else:
            logger.warning(f"No position or template provided for field {field_name}")
            return False
        
        # Clear field (select all and delete)
        press('ctrl', presses=1)
        press('a')
        press('delete')
        
        # Enter value
        write(value)
        
        # Move to next field
        press('tab')
        
        logger.debug(f"Filled field {field_name} with value: {value[:20]}...")
        return True
        
    except Exception as e:
        logger.error(f"Error filling field {field_name}: {e}")
        return False


def fill_form(fields: Dict[str, Dict[str, any]]) -> bool:
    """
    Fill multiple form fields
    
    Args:
        fields: Dictionary mapping field names to field configs:
                {
                    'field_name': {
                        'value': 'value_to_enter',
                        'position': (x, y),  # Optional
                        'template': 'template.png'  # Optional
                    }
                }
        
    Returns:
        True if all fields filled successfully, False otherwise
    """
    try:
        for field_name, field_config in fields.items():
            value = field_config.get('value', '')
            position = field_config.get('position')
            template = field_config.get('template')
            
            if not fill_form_field(field_name, value, position, template):
                logger.error(f"Failed to fill field {field_name}")
                return False
            
            time.sleep(0.2)  # Small delay between fields
        
        logger.info("Form filled successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error filling form: {e}")
        return False


def submit_form(submit_button_template: Optional[str] = None,
               submit_button_position: Optional[Tuple[int, int]] = None) -> bool:
    """
    Submit a form
    
    Args:
        submit_button_template: Optional template image for submit button
        submit_button_position: Optional (x, y) coordinates for submit button
        
    Returns:
        True if form submitted successfully, False otherwise
    """
    try:
        if submit_button_template:
            if press_template(submit_button_template):
                logger.info("Form submitted via template")
                return True
            else:
                logger.warning(f"Could not find submit button template: {submit_button_template}")
                return False
        
        elif submit_button_position:
            if click_at_position(submit_button_position[0], submit_button_position[1]):
                logger.info("Form submitted via position")
                return True
            else:
                logger.warning("Could not click submit button at position")
                return False
        
        else:
            # Default: press Enter
            press('enter')
            logger.info("Form submitted via Enter key")
            return True
        
    except Exception as e:
        logger.error(f"Error submitting form: {e}")
        return False


def fill_and_submit_form(fields: Dict[str, Dict[str, any]],
                         submit_button_template: Optional[str] = None,
                         submit_button_position: Optional[Tuple[int, int]] = None) -> bool:
    """
    Fill form fields and submit
    
    Args:
        fields: Dictionary of form fields (see fill_form)
        submit_button_template: Optional template for submit button
        submit_button_position: Optional position for submit button
        
    Returns:
        True if form filled and submitted successfully, False otherwise
    """
    if not fill_form(fields):
        return False
    
    time.sleep(0.5)  # Brief pause before submission
    
    return submit_form(submit_button_template, submit_button_position)


def select_dropdown(dropdown_template: Optional[str] = None,
                   dropdown_position: Optional[Tuple[int, int]] = None,
                   option_index: int = 0) -> bool:
    """
    Select an option from a dropdown
    
    Args:
        dropdown_template: Optional template for dropdown
        dropdown_position: Optional position for dropdown
        option_index: Index of option to select (0-based)
        
    Returns:
        True if option selected successfully, False otherwise
    """
    try:
        # Click dropdown
        if dropdown_template:
            if not press_template(dropdown_template):
                return False
        elif dropdown_position:
            if not click_at_position(dropdown_position[0], dropdown_position[1]):
                return False
        else:
            logger.warning("No dropdown template or position provided")
            return False
        
        time.sleep(0.5)
        
        # Navigate to option
        for _ in range(option_index):
            press('down')
            time.sleep(0.1)
        
        # Select option
        press('enter')
        
        logger.debug(f"Selected dropdown option at index {option_index}")
        return True
        
    except Exception as e:
        logger.error(f"Error selecting dropdown option: {e}")
        return False


def select_radio_button(button_template: Optional[str] = None,
                       button_position: Optional[Tuple[int, int]] = None) -> bool:
    """
    Select a radio button
    
    Args:
        button_template: Optional template for radio button
        button_position: Optional position for radio button
        
    Returns:
        True if radio button selected, False otherwise
    """
    try:
        if button_template:
            return press_template(button_template)
        elif button_position:
            return click_at_position(button_position[0], button_position[1])
        else:
            logger.warning("No radio button template or position provided")
            return False
    except Exception as e:
        logger.error(f"Error selecting radio button: {e}")
        return False


def check_checkbox(checkbox_template: Optional[str] = None,
                  checkbox_position: Optional[Tuple[int, int]] = None,
                  checked: bool = True) -> bool:
    """
    Check or uncheck a checkbox
    
    Args:
        checkbox_template: Optional template for checkbox
        checkbox_position: Optional position for checkbox
        checked: True to check, False to uncheck
        
    Returns:
        True if checkbox state changed, False otherwise
    """
    try:
        # Click checkbox
        if checkbox_template:
            if not press_template(checkbox_template):
                return False
        elif checkbox_position:
            if not click_at_position(checkbox_position[0], checkbox_position[1]):
                return False
        else:
            logger.warning("No checkbox template or position provided")
            return False
        
        # If unchecking and already checked, click again
        if not checked:
            time.sleep(0.2)
            if checkbox_template:
                press_template(checkbox_template)
            elif checkbox_position:
                click_at_position(checkbox_position[0], checkbox_position[1])
        
        logger.debug(f"Checkbox {'checked' if checked else 'unchecked'}")
        return True
        
    except Exception as e:
        logger.error(f"Error checking checkbox: {e}")
        return False

