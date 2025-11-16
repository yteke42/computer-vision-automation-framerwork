"""
State machine implementation
Manages workflow states and transitions
"""

import time
import sys
import os
import gc
from typing import Optional, Tuple

# Import vision and automation modules
from src.vision import template_matcher, screenshot_handler, ocr_engine
from src.automation import ui_interaction, window_manager
from src.utils import process_monitor, memory_manager
from src.database import task_repository

# Failsafe: track last log time
last_log_time = time.time()

def log(msg):
    """Log message with timestamp"""
    global last_log_time
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")
    last_log_time = time.time()

# Target process name (configurable)
TARGET_PROCESS = os.getenv('TARGET_PROCESS', 'TargetApplication.exe')

#You should change these states based on your application that you automate
class WorkflowState:
    """Workflow state constants"""
    IDLE = "IDLE"
    WAITING = "WAITING"
    PROCESSING = "PROCESSING"
    CONFIRMATION = "CONFIRMATION"
    SELECTION = "SELECTION"
    LOADING = "LOADING"
    ACTIVE = "ACTIVE"
    COMPLETION = "COMPLETION"
    RESET = "RESET"

# Stateful debug logging to avoid repeated logs
last_debug = {
    'idle': {'score': 0.0, 'found': False},
    'waiting': {'score': 0.0, 'found': False},
    'confirmation': {'score': 0.0, 'found': False},
    'selection': {'score': 0.0, 'found': False},
}

def is_idle_state():
    """Check if in IDLE state"""
    found, score, loc = template_matcher.match_template('idle_button.png', threshold=0.7)
    key = 'idle'
    last_debug[key]['score'] = score
    last_debug[key]['found'] = found
    return found, score

def is_waiting_state():
    """Check if in WAITING state"""
    found, score, loc = template_matcher.match_template('waiting_screen.png', threshold=0.7)
    key = 'waiting'
    last_debug[key]['score'] = score
    last_debug[key]['found'] = found
    return found, score

def is_confirmation_state():
    """Check if confirmation dialog is present"""
    found, score, loc = template_matcher.match_template('confirmation_dialog.png', threshold=0.7)
    key = 'confirmation'
    last_debug[key]['score'] = score
    last_debug[key]['found'] = found
    return found, score

def is_selection_state():
    """Check if in selection screen"""
    found, score, loc = template_matcher.match_template('selection_screen.png', threshold=0.7)
    key = 'selection'
    last_debug[key]['score'] = score
    last_debug[key]['found'] = found
    return found, score

def is_in_queue():
    """Check if in processing queue"""
    found, score, loc = template_matcher.match_template('in_queue.png', threshold=0.7)
    return found, score

def is_active_state():
    """Check if in active processing state"""
    # Check if target process is running and active state template is found
    if process_monitor.is_process_running(TARGET_PROCESS):
        found, score, loc = template_matcher.match_template('active_state.png', threshold=0.7)
        if found and score > 0.95:
            return True, score
    return False, 0.0

def is_loading_state():
    """Check if in loading screen"""
    # Target process running but active state template NOT found
    if process_monitor.is_process_running(TARGET_PROCESS):
        found, score, loc = template_matcher.match_template('active_state.png', threshold=0.7)
        if not (found and score > 0.95):
            return True, 1.0
    return False, 0.0

def handle_idle_state():
    """Handle IDLE state - start workflow"""
    ui_interaction.press_template_fast("idle_button.png")
    # Navigate to processing options
    ui_interaction.press_template_with_retry("start_option.png")
    ui_interaction.press_template_fast("confirm_button.png")

def handle_waiting_state():
    """Handle WAITING state - initiate processing"""
    ui_interaction.press_template("start_processing.png")

def handle_confirmation_state():
    """Handle CONFIRMATION state - accept confirmation"""
    ui_interaction.press_template("accept_button.png")

def handle_selection_state():
    """Handle SELECTION state - make selection"""
    # Selection coordinates
    #You should change these coordinates based on your app that you are automating
    selection_coords = [
        (685, 169), (562, 618), (385, 171), (562, 618), (687, 451), (562, 618)
    ]
    
    def still_in_selection():
        """Check if still in selection screen"""
        found, score, _ = template_matcher.match_template('selection_screen.png', threshold=0.7)
        return found and score > 0.95
    
    def check_for_state_change():
        """Check if we've left selection screen"""
        if not still_in_selection():
            return True
        
        # Check if selection was successful
        found, score, _ = template_matcher.match_template('selection_confirmed.png', threshold=0.7)
        if found and score > 0.95:
            log("[INFO] Selection successfully confirmed!")
            return True
            
        return False
    
    for x, y in selection_coords:
        # Check for state change before attempting click
        if check_for_state_change():
            break
            
        if not ui_interaction.safe_click(x, y, state_check_func=still_in_selection):
            break
        
        # Quick check for error
        time.sleep(0.2)
        
        # Check for error dialog
        found_error, score_error, _ = template_matcher.match_template('error_dialog.png', threshold=0.7)
        if found_error and score_error > 0.95:
            log("[INFO] Detected error dialog. Dismissing...")
            pos_error = template_matcher.find_template_position('error_dialog.png')
            if pos_error is not None:
                ui_interaction.press(*pos_error)
                log("[INFO] Error dialog dismissed. Re-attempting selection...")
                time.sleep(0.5)
                
                if check_for_state_change():
                    break
                
                if still_in_selection():
                    ui_interaction.safe_click(x, y, state_check_func=still_in_selection)
                    time.sleep(0.2)
        
        if check_for_state_change():
            break
            
        time.sleep(0.1)

def handle_active_state():
    """Handle ACTIVE state - perform active processing actions"""
    log("[ACTION] Active state! Running active processing logic...")
    
    # Initial setup actions
    ui_interaction.perform_initial_setup()
    
    last_check_time = time.time()
    last_periodic_time = time.time()
    
    try:
        while process_monitor.is_process_running(TARGET_PROCESS):
            # Main processing loop
            ui_interaction.perform_main_action()
            ui_interaction.perform_secondary_action()
            
            wait_total = 240  # 4 minutes
            wait_interval = 1
            elapsed = 0
            log("[INFO] Waiting ~240 seconds before next action cycle...")
            
            while elapsed < wait_total and process_monitor.is_process_running(TARGET_PROCESS):
                # Periodic actions every 10 minutes
                if time.time() - last_check_time >= 600:
                    ui_interaction.perform_periodic_action()
                    last_check_time = time.time()
                
                # Frequent actions every 2 minutes
                if time.time() - last_periodic_time >= 120:
                    ui_interaction.perform_frequent_action()
                    last_periodic_time = time.time()
                
                time.sleep(wait_interval)
                elapsed += wait_interval
    except KeyboardInterrupt:
        log("\nStopped by User.")

def handle_completion_state():
    """Handle COMPLETION state - process completion screens"""
    log("[INFO] Starting completion screen handling...")
    
    # Handle completion dialogs
    completion_start = time.time()
    while time.time() - completion_start < 15:
        found_end, score_end, _ = template_matcher.match_template('completion_end.png', threshold=0.7)
        if found_end and score_end > 0.95:
            handle_reset_state()
            return
        
        found, score, loc = template_matcher.match_template('completion_screen.png', threshold=0.7)
        if found and score > 0.95:
            log("[INFO] Completion screen detected! Looking for skip button...")
            found_skip, score_skip, loc_skip = template_matcher.match_template('skip_button.png', threshold=0.7)
            if found_skip and score_skip > 0.95:
                pos = template_matcher.find_template_position('skip_button.png')
                if pos is not None:
                    ui_interaction.press(*pos)
                time.sleep(2)
            break
        time.sleep(1)
    
    # Handle confirmation dialogs
    ui_interaction.click_at_position(632, 392)
    time.sleep(2)
    ui_interaction.click_at_position(620, 680)
    time.sleep(5)
    
    # Keep clicking skip/ok buttons as long as they appear
    while True:
        found_end, score_end, _ = template_matcher.match_template('completion_end.png', threshold=0.7)
        if found_end and score_end > 0.95:
            handle_reset_state()
            return
        
        # Check for continue buttons
        for continue_btn in ['continue_button1.png', 'continue_button2.png']:
            found_continue, score_continue, loc_continue = template_matcher.match_template(continue_btn, threshold=0.7)
            if found_continue and score_continue > 0.95:
                pos = template_matcher.find_template_position(continue_btn)
                if pos is not None:
                    ui_interaction.press(*pos)
                time.sleep(2)
                return
        
        # Check for reset buttons
        for reset_png in ['reset_button.png', 'reset_button2.png']:
            found_reset, score_reset, loc_reset = template_matcher.match_template(reset_png, threshold=0.7)
            if found_reset and score_reset > 0.95:
                return
        
        ui_interaction.move_to_position(817, 684)
        
        # Check for skip/ok buttons
        found_skip, score_skip, loc_skip = template_matcher.match_template('skip_any.png', threshold=0.7)
        if found_skip and score_skip > 0.95:
            pos = template_matcher.find_template_position('skip_any.png')
            if pos is not None:
                ui_interaction.click_at_position(632, 392)  # Handle potential bug
                time.sleep(2)
                ui_interaction.press(*pos)
            time.sleep(1)
            continue
        else:
            # Wait a short time to see if another appears
            waited = 0
            while waited < 5:
                time.sleep(0.2)
                waited += 0.2
                found_skip, score_skip, loc_skip = template_matcher.match_template('skip_any.png', threshold=0.7)
                if found_skip and score_skip > 0.95:
                    break
            else:
                break
    
    ui_interaction.move_to_position(817, 684)

def handle_reset_state():
    """Handle RESET state - reset and check progress"""
    ui_interaction.move_to_position(817, 684)
    
    for reset_png in ['reset_button.png', 'reset_button2.png', 'reset_button3.png', 'completion_end.png']:
        found_reset, score_reset, loc_reset = template_matcher.match_template(reset_png, threshold=0.7)
        if found_reset and score_reset > 0.95:
            log("[INFO] Moving to profile/info screen.")
            ui_interaction.click_at_position(1094, 23)
            time.sleep(0.5)
            
            # Detect progress and update database after each cycle
            progress = ocr_engine.extract_progress_from_region(region=(1089, 59, 17, 13))
            if progress is not None:
                task_id = os.getenv('TASK_ID')
                if task_id:
                    task_repository.task_manager.update_task_progress(int(task_id), progress)
                    
                    # Check if completion reached
                    if progress >= 100:
                        log("[INFO] Task reached completion. Terminating session.")
                        from src.automation import session_terminator
                        session_terminator.terminate_session()
                        log("[INFO] Completion reached. Exiting script.")
                        sys.exit(0)
            
            log("[INFO] Reset handling complete.")
            break

def detect_state(last_state: Optional[str] = None) -> Tuple[Optional[str], float]:
    """
    Detect current workflow state
    Returns: (state, confidence_score)
    """
    # Check for completion if we were in active/loading states and process stopped
    if last_state in [WorkflowState.ACTIVE, WorkflowState.LOADING] and not process_monitor.is_process_running(TARGET_PROCESS):
        return WorkflowState.COMPLETION, 1.0
    
    # Check states in priority order
    found, score = is_confirmation_state()
    if found:
        return WorkflowState.CONFIRMATION, score
    
    found, score = is_selection_state()
    if found:
        return WorkflowState.SELECTION, score
    
    found, score = is_in_queue()
    if found:
        return WorkflowState.PROCESSING, score
    
    found, score = is_waiting_state()
    if found:
        return WorkflowState.WAITING, score
    
    found, score = is_idle_state()
    if found:
        return WorkflowState.IDLE, score
    
    found, score = is_active_state()
    if found:
        return WorkflowState.ACTIVE, score
    
    found, score = is_loading_state()
    if found:
        return WorkflowState.LOADING, score
    
    # Detect RESET by looking for reset buttons or completion end
    found, score, _ = template_matcher.match_template('reset_button.png', threshold=0.7)
    if found and score > 0.95:
        return WorkflowState.RESET, score
    
    found, score, _ = template_matcher.match_template('completion_end.png', threshold=0.7)
    if found and score > 0.95:
        return WorkflowState.RESET, score
    
    return None, 0.0

def main():
    """Main state machine loop"""
    log("[INFO] Starting state machine...")
    window_manager.move_application_window_top_left()
    time.sleep(1)
    
    # Check initial progress
    progress = ocr_engine.extract_progress_from_region(region=(1089, 59, 17, 13))
    if progress and progress >= 100:
        log("[INFO] Task already at completion. Updating database and terminating session.")
        task_id = os.getenv('TASK_ID')
        if task_id:
            task_repository.task_manager.update_task_progress(int(task_id), 100)
        
        from src.automation import session_terminator
        session_terminator.terminate_session()
        log("[INFO] Completion reached. Exiting script.")
        sys.exit(0)

    time.sleep(0.5)
    current_state = None
    last_state = None
    last_score = 0.0
    global last_log_time
    iteration_count = 0
    
    try:
        while True:
            current_state, score = detect_state(last_state)
            iteration_count += 1

            # Memory cleanup every 100 iterations
            if iteration_count % 100 == 0:
                memory_manager.cleanup_memory()

            # Failsafe: if no log for 6 minutes, reset
            if time.time() - last_log_time > 360:
                log("[FAILSAFE] No log for 6 minutes, resetting application.")
                try:
                    time.sleep(2)
                    ui_interaction.click_at_position(632, 392)
                    time.sleep(2)
                    ui_interaction.click_at_position(620, 680)
                    time.sleep(2)
                    ui_interaction.click_at_position(1091, 44)
                    last_log_time = time.time()
                except Exception as e:
                    log(f"[ERROR] Failsafe failed: {e}")

            if current_state != last_state and score > 0.95:
                log(f"[STATE] Transition: {last_state} -> {current_state} (score={score:.2f})")
                
                # Handle state transitions
                if current_state == WorkflowState.IDLE:
                    handle_idle_state()
                if current_state == WorkflowState.WAITING:
                    handle_waiting_state()
                if current_state == WorkflowState.PROCESSING:
                    pass  # Just wait
                if current_state == WorkflowState.CONFIRMATION:
                    handle_confirmation_state()
                if current_state == WorkflowState.SELECTION:
                    handle_selection_state()
                if current_state == WorkflowState.ACTIVE:
                    handle_active_state()
                if current_state == WorkflowState.COMPLETION:
                    log("[INFO] Completion state detected.")
                    handle_completion_state()
                if current_state == WorkflowState.RESET:
                    handle_reset_state()
                
                last_state = current_state
                last_score = score
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("Stopped by user")
    except Exception as e:
        log(f"[FATAL ERROR] Script crashed: {e}")
    finally:
        memory_manager.cleanup_memory()

if __name__ == "__main__":
    main()
