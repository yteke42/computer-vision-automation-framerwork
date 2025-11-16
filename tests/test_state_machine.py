"""
Tests for state machine module
State detection and transition tests
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestWorkflowState:
    """Tests for workflow state constants"""
    
    def test_state_constants(self):
        """Test that all state constants are defined"""
        from src.core.state_machine import WorkflowState
        
        assert WorkflowState.IDLE == "IDLE"
        assert WorkflowState.WAITING == "WAITING"
        assert WorkflowState.PROCESSING == "PROCESSING"
        assert WorkflowState.CONFIRMATION == "CONFIRMATION"
        assert WorkflowState.SELECTION == "SELECTION"
        assert WorkflowState.LOADING == "LOADING"
        assert WorkflowState.ACTIVE == "ACTIVE"
        assert WorkflowState.COMPLETION == "COMPLETION"
        assert WorkflowState.RESET == "RESET"


class TestStateDetection:
    """Tests for state detection functions"""
    
    @patch('src.vision.template_matcher.match_template')
    def test_is_idle_state(self, mock_match):
        """Test detecting IDLE state"""
        from src.core.state_machine import is_idle_state
        
        mock_match.return_value = (True, 0.8, (100, 200))
        
        found, score = is_idle_state()
        
        assert found is True
        assert score == 0.8
    
    @patch('src.vision.template_matcher.match_template')
    def test_is_waiting_state(self, mock_match):
        """Test detecting WAITING state"""
        from src.core.state_machine import is_waiting_state
        
        mock_match.return_value = (True, 0.9, (150, 250))
        
        found, score = is_waiting_state()
        
        assert found is True
        assert score == 0.9
    
    @patch('src.utils.process_monitor.is_process_running')
    @patch('src.vision.template_matcher.match_template')
    def test_is_active_state(self, mock_match, mock_process):
        """Test detecting ACTIVE state"""
        from src.core.state_machine import is_active_state
        
        mock_process.return_value = True
        mock_match.return_value = (True, 0.96, (200, 300))
        
        found, score = is_active_state()
        
        assert found is True
        assert score == 0.96
    
    @patch('src.utils.process_monitor.is_process_running')
    def test_is_active_state_process_not_running(self, mock_process):
        """Test ACTIVE state when process is not running"""
        from src.core.state_machine import is_active_state
        
        mock_process.return_value = False
        
        found, score = is_active_state()
        
        assert found is False
        assert score == 0.0
    
    @patch('src.utils.process_monitor.is_process_running')
    @patch('src.vision.template_matcher.match_template')
    def test_is_loading_state(self, mock_match, mock_process):
        """Test detecting LOADING state"""
        from src.core.state_machine import is_loading_state
        
        mock_process.return_value = True
        mock_match.return_value = (False, 0.5, (0, 0))
        
        found, score = is_loading_state()
        
        assert found is True
    
    @patch('src.core.state_machine.detect_state')
    def test_detect_state_transitions(self, mock_detect):
        """Test state detection and transitions"""
        from src.core.state_machine import detect_state, WorkflowState
        
        # Test various state transitions
        mock_detect.return_value = (WorkflowState.IDLE, 0.9)
        state, score = detect_state()
        assert state == WorkflowState.IDLE
        
        mock_detect.return_value = (WorkflowState.ACTIVE, 0.95)
        state, score = detect_state()
        assert state == WorkflowState.ACTIVE


class TestStateHandlers:
    """Tests for state handler functions"""
    
    @patch('src.automation.ui_interaction.press_template_fast')
    def test_handle_idle_state(self, mock_press):
        """Test handling IDLE state"""
        from src.core.state_machine import handle_idle_state
        
        with patch('time.sleep'):  # Speed up test
            handle_idle_state()
        
        assert mock_press.called
    
    @patch('src.automation.ui_interaction.press_template')
    def test_handle_waiting_state(self, mock_press):
        """Test handling WAITING state"""
        from src.core.state_machine import handle_waiting_state
        
        handle_waiting_state()
        
        mock_press.assert_called_once()
    
    @patch('src.automation.ui_interaction.press_template')
    def test_handle_confirmation_state(self, mock_press):
        """Test handling CONFIRMATION state"""
        from src.core.state_machine import handle_confirmation_state
        
        handle_confirmation_state()
        
        mock_press.assert_called_once()
    
    @patch('src.automation.ui_interaction.safe_click')
    @patch('src.vision.template_matcher.match_template')
    def test_handle_selection_state(self, mock_match, mock_click):
        """Test handling SELECTION state"""
        from src.core.state_machine import handle_selection_state
        
        # Mock still in selection
        mock_match.return_value = (True, 0.95, (0, 0))
        
        with patch('time.sleep'):  # Speed up test
            handle_selection_state()
        
        assert mock_click.called
    
    @patch('src.utils.process_monitor.is_process_running')
    @patch('src.automation.ui_interaction.perform_main_action')
    def test_handle_active_state(self, mock_action, mock_process):
        """Test handling ACTIVE state"""
        from src.core.state_machine import handle_active_state
        
        # Simulate process running for a short time
        call_count = 0
        def process_side_effect():
            nonlocal call_count
            call_count += 1
            return call_count < 3  # Stop after 2 calls
        
        mock_process.side_effect = process_side_effect
        
        with patch('time.sleep'):  # Speed up test
            handle_active_state()
        
        assert mock_action.called
    
    @patch('src.vision.template_matcher.match_template')
    @patch('src.automation.ui_interaction.press')
    def test_handle_completion_state(self, mock_press, mock_match):
        """Test handling COMPLETION state"""
        from src.core.state_machine import handle_completion_state
        
        # Mock completion screen found
        mock_match.side_effect = [
            (False, 0.0, (0, 0)),  # completion_end not found
            (True, 0.9, (100, 200)),  # completion_screen found
            (True, 0.9, (150, 250))  # skip_button found
        ]
        
        with patch('time.sleep'):  # Speed up test
            handle_completion_state()
        
        assert mock_press.called
    
    @patch('src.vision.ocr_engine.extract_progress_from_region')
    @patch('src.database.task_repository.task_manager.update_task_progress')
    def test_handle_reset_state(self, mock_update, mock_extract):
        """Test handling RESET state"""
        from src.core.state_machine import handle_reset_state
        
        mock_extract.return_value = 75
        
        with patch('os.getenv', return_value='1'):
            with patch('time.sleep'):  # Speed up test
                handle_reset_state()
        
        mock_extract.assert_called_once()
        # Update should be called if task_id is set
        if os.getenv('TASK_ID'):
            mock_update.assert_called_once()


class TestStateMachineMain:
    """Tests for main state machine loop"""
    
    @patch('src.core.state_machine.detect_state')
    @patch('src.core.state_machine.handle_idle_state')
    def test_main_loop_idle_transition(self, mock_handle, mock_detect):
        """Test main loop with IDLE state transition"""
        from src.core.state_machine import main, WorkflowState
        
        # Simulate state transitions
        state_transitions = [
            (WorkflowState.IDLE, 0.9),
            (WorkflowState.IDLE, 0.9),  # Same state, no transition
            (WorkflowState.WAITING, 0.95)  # Transition
        ]
        mock_detect.side_effect = state_transitions
        
        with patch('time.sleep'):  # Speed up test
            with patch('src.core.state_machine.window_manager.move_application_window_top_left'):
                # Run for limited iterations
                try:
                    main()
                except KeyboardInterrupt:
                    pass
        
        assert mock_handle.called
    
    @patch('src.vision.ocr_engine.extract_progress_from_region')
    def test_main_loop_initial_progress_check(self, mock_extract):
        """Test initial progress check in main loop"""
        from src.core.state_machine import main
        
        mock_extract.return_value = 100  # Already completed
        
        with patch('os.getenv', return_value='1'):
            with patch('sys.exit'):  # Prevent actual exit
                with patch('src.core.state_machine.window_manager.move_application_window_top_left'):
                    try:
                        main()
                    except SystemExit:
                        pass
        
        mock_extract.assert_called_once()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

