"""
Tests for automation module
UI interaction and session management tests
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestUIInteraction:
    """Tests for UI interaction functionality"""
    
    @patch('pyautogui.click')
    @patch('pyautogui.moveTo')
    def test_click_at_position(self, mock_move, mock_click):
        """Test clicking at a specific position"""
        from src.automation import ui_interaction
        
        ui_interaction.click_at_position(100, 200)
        mock_move.assert_called_once()
        mock_click.assert_called_once()
    
    @patch('pyautogui.press')
    def test_press_key(self, mock_press):
        """Test pressing a keyboard key"""
        from src.automation import ui_interaction
        
        ui_interaction.press('enter')
        mock_press.assert_called_once_with('enter')
    
    @patch('src.vision.template_matcher.find_template_position')
    @patch('pyautogui.click')
    def test_press_template(self, mock_click, mock_find):
        """Test clicking on a template"""
        from src.automation import ui_interaction
        
        mock_find.return_value = (100, 200)
        result = ui_interaction.press_template("button.png")
        
        assert result is True
        mock_click.assert_called_once()
    
    @patch('src.vision.template_matcher.find_template_position')
    def test_press_template_not_found(self, mock_find):
        """Test pressing template when not found"""
        from src.automation import ui_interaction
        
        mock_find.return_value = None
        result = ui_interaction.press_template("nonexistent.png")
        
        assert result is False
    
    @patch('src.vision.template_matcher.match_template')
    @patch('pyautogui.click')
    def test_press_template_with_retry(self, mock_click, mock_match):
        """Test pressing template with retry mechanism"""
        from src.automation import ui_interaction
        
        # First call fails, second succeeds
        mock_match.side_effect = [
            (False, 0.5, (0, 0)),
            (True, 0.9, (100, 200))
        ]
        
        with patch('time.sleep'):  # Speed up test
            result = ui_interaction.press_template_with_retry("button.png", max_attempts=2)
        
        assert result is True
        assert mock_match.call_count == 2


class TestWindowManager:
    """Tests for window management functionality"""
    
    @patch('pygetwindow.getWindowsWithTitle')
    @patch('pyautogui.click')
    def test_focus_window(self, mock_click, mock_get_windows):
        """Test focusing a window"""
        from src.automation import window_manager
        
        mock_window = Mock()
        mock_window.activate = Mock()
        mock_get_windows.return_value = [mock_window]
        
        result = window_manager.focus_window("Test Application")
        
        assert result is True
        mock_window.activate.assert_called_once()
    
    @patch('pygetwindow.getWindowsWithTitle')
    def test_focus_window_not_found(self, mock_get_windows):
        """Test focusing window that doesn't exist"""
        from src.automation import window_manager
        
        mock_get_windows.return_value = []
        
        result = window_manager.focus_window("Nonexistent App")
        assert result is False
    
    @patch('pygetwindow.getWindowsWithTitle')
    @patch('pyautogui.moveTo')
    def test_move_window_to_position(self, mock_move, mock_get_windows):
        """Test moving window to specific position"""
        from src.automation import window_manager
        
        mock_window = Mock()
        mock_window.moveTo = Mock()
        mock_get_windows.return_value = [mock_window]
        
        result = window_manager.move_window_to_position("Test App", 0, 0)
        
        assert result is True
        mock_window.moveTo.assert_called_once_with(0, 0)
    
    @patch('pygetwindow.getWindowsWithTitle')
    def test_move_application_window_top_left(self, mock_get_windows):
        """Test moving application window to top-left"""
        from src.automation import window_manager
        
        mock_window = Mock()
        mock_window.moveTo = Mock()
        mock_get_windows.return_value = [mock_window]
        
        with patch('os.getenv', return_value='TestApp.exe'):
            result = window_manager.move_application_window_top_left()
        
        assert result is True


class TestSessionManager:
    """Tests for session management functionality"""
    
    @patch('src.automation.window_manager.focus_window')
    @patch('src.automation.ui_interaction.press')
    @patch('src.utils.process_monitor.wait_for_process')
    def test_initialize_session(self, mock_wait, mock_press, mock_focus):
        """Test session initialization"""
        from src.automation import session_manager
        
        mock_wait.return_value = True
        mock_focus.return_value = True
        
        with patch('time.sleep'):  # Speed up test
            result = session_manager.initialize_session("test_credentials")
        
        assert result is True
        mock_wait.assert_called_once()
    
    @patch('src.utils.process_monitor.wait_for_process')
    def test_initialize_session_timeout(self, mock_wait):
        """Test session initialization with timeout"""
        from src.automation import session_manager
        
        mock_wait.return_value = False
        
        result = session_manager.initialize_session("test_credentials")
        assert result is False
    
    @patch('src.automation.window_manager.focus_window')
    @patch('pyautogui.click')
    def test_terminate_session(self, mock_click, mock_focus):
        """Test session termination"""
        from src.automation import session_terminator
        
        mock_focus.return_value = True
        
        with patch('time.sleep'):  # Speed up test
            result = session_terminator.terminate_session()
        
        assert result is True
        mock_focus.assert_called_once()


class TestPopupHandler:
    """Tests for popup handling functionality"""
    
    @patch('src.vision.template_matcher.match_template')
    @patch('pyautogui.click')
    def test_handle_popup_found(self, mock_click, mock_match):
        """Test handling popup when found"""
        from src.automation import popup_handler
        
        mock_match.return_value = (True, 0.9, (100, 200))
        
        with patch('time.sleep'):  # Speed up test
            result = popup_handler.handle_popup("close_button.png")
        
        assert result is True
        mock_click.assert_called_once()
    
    @patch('src.vision.template_matcher.match_template')
    def test_handle_popup_not_found(self, mock_match):
        """Test handling popup when not found"""
        from src.automation import popup_handler
        
        mock_match.return_value = (False, 0.3, (0, 0))
        
        result = popup_handler.handle_popup("close_button.png")
        assert result is False
    
    @patch('src.vision.template_matcher.find_template_position')
    @patch('pyautogui.click')
    def test_dismiss_all_popups(self, mock_click, mock_find):
        """Test dismissing all popups"""
        from src.automation import popup_handler
        
        # Simulate multiple popups
        mock_find.side_effect = [(100, 200), (300, 400), None]
        
        with patch('time.sleep'):  # Speed up test
            result = popup_handler.dismiss_all_popups(["popup1.png", "popup2.png"])
        
        assert mock_click.call_count == 2  # Two popups dismissed


class TestFormHandler:
    """Tests for form handling functionality"""
    
    @patch('pyautogui.write')
    @patch('pyautogui.press')
    def test_fill_form_field(self, mock_press, mock_write):
        """Test filling a form field"""
        from src.automation import form_handler
        
        form_handler.fill_form_field("username", "test_user")
        
        mock_write.assert_called_once_with("test_user")
        mock_press.assert_called_once_with('tab')
    
    @patch('src.vision.template_matcher.find_template_position')
    @patch('pyautogui.click')
    @patch('pyautogui.write')
    def test_submit_form(self, mock_write, mock_click, mock_find):
        """Test submitting a form"""
        from src.automation import form_handler
        
        mock_find.return_value = (500, 600)
        
        result = form_handler.submit_form("submit_button.png")
        
        assert result is True
        mock_click.assert_called_once()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
