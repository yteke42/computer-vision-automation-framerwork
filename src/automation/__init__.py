"""
UI automation module
Handles automated interactions with desktop applications
"""

from .ui_interaction import (
    click_at_position,
    press,
    write,
    press_template,
    press_template_fast,
    press_template_with_retry,
    safe_click,
    move_to_position,
    drag_mouse,
    scroll,
    wait_for_template
)

from .window_manager import (
    focus_window,
    move_window_to_position,
    move_application_window_top_left,
    get_window_by_title,
    is_window_visible,
    maximize_window,
    minimize_window,
    restore_window,
    get_window_size,
    get_window_position,
    resize_window
)

from .session_manager import (
    start_client_application,
    wait_for_client_ready,
    authenticate,
    navigate_initial_screens,
    wait_for_application_ready,
    initialize_session,
    parse_credentials
)

from .session_terminator import (
    terminate_session,
    terminate_session_by_template,
    force_terminate_session,
    cleanup_session
)

from .popup_handler import (
    handle_popup,
    dismiss_all_popups,
    wait_for_popup_and_handle,
    handle_popup_windows,
    check_and_dismiss_popup,
    handle_error_dialog
)

from .form_handler import (
    fill_form_field,
    fill_form,
    submit_form,
    fill_and_submit_form,
    select_dropdown,
    select_radio_button,
    check_checkbox
)

__all__ = [
    # UI Interaction
    'click_at_position',
    'press',
    'write',
    'press_template',
    'press_template_fast',
    'press_template_with_retry',
    'safe_click',
    'move_to_position',
    'drag_mouse',
    'scroll',
    'wait_for_template',
    # Window Management
    'focus_window',
    'move_window_to_position',
    'move_application_window_top_left',
    'get_window_by_title',
    'is_window_visible',
    'maximize_window',
    'minimize_window',
    'restore_window',
    'get_window_size',
    'get_window_position',
    'resize_window',
    # Session Management
    'start_client_application',
    'wait_for_client_ready',
    'authenticate',
    'navigate_initial_screens',
    'wait_for_application_ready',
    'initialize_session',
    'parse_credentials',
    # Session Termination
    'terminate_session',
    'terminate_session_by_template',
    'force_terminate_session',
    'cleanup_session',
    # Popup Handling
    'handle_popup',
    'dismiss_all_popups',
    'wait_for_popup_and_handle',
    'handle_popup_windows',
    'check_and_dismiss_popup',
    'handle_error_dialog',
    # Form Handling
    'fill_form_field',
    'fill_form',
    'submit_form',
    'fill_and_submit_form',
    'select_dropdown',
    'select_radio_button',
    'check_checkbox'
]
