"""
Tests for vision module
Template matching, OCR, and image processing tests
"""

import pytest
import numpy as np
import cv2
import os
from unittest.mock import Mock, patch, MagicMock
from PIL import Image

# Import modules to test
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.vision import template_matcher, screenshot_handler, ocr_engine, image_processor


class TestTemplateMatcher:
    """Tests for template matching functionality"""
    
    def test_load_template_success(self, tmp_path):
        """Test loading a template image successfully"""
        # Create a dummy template file
        template_path = tmp_path / "test_template.png"
        test_image = np.zeros((100, 100, 3), dtype=np.uint8)
        cv2.imwrite(str(template_path), test_image)
        
        with patch('src.vision.template_matcher.TEMPLATES_DIR', str(tmp_path)):
            template = template_matcher.load_template("test_template.png")
            assert template is not None
            assert isinstance(template, np.ndarray)
    
    def test_load_template_not_found(self, tmp_path):
        """Test loading a non-existent template"""
        with patch('src.vision.template_matcher.TEMPLATES_DIR', str(tmp_path)):
            with pytest.raises(FileNotFoundError):
                template_matcher.load_template("nonexistent.png")
    
    @patch('src.vision.template_matcher.screenshot_handler.screenshot_cv')
    def test_match_template_found(self, mock_screenshot, tmp_path):
        """Test template matching when template is found"""
        # Create template and screen images
        template_path = tmp_path / "button.png"
        template_img = np.ones((50, 50, 3), dtype=np.uint8) * 255
        cv2.imwrite(str(template_path), template_img)
        
        # Create screen with template in it
        screen_img = np.zeros((200, 200, 3), dtype=np.uint8)
        screen_img[50:100, 50:100] = template_img
        mock_screenshot.return_value = screen_img
        
        with patch('src.vision.template_matcher.TEMPLATES_DIR', str(tmp_path)):
            found, score, location = template_matcher.match_template("button.png", threshold=0.5)
            assert found is True
            assert score >= 0.5
            assert isinstance(location, tuple)
            assert len(location) == 2
    
    @patch('src.vision.template_matcher.screenshot_handler.screenshot_cv')
    def test_match_template_not_found(self, mock_screenshot, tmp_path):
        """Test template matching when template is not found"""
        template_path = tmp_path / "button.png"
        template_img = np.ones((50, 50, 3), dtype=np.uint8) * 255
        cv2.imwrite(str(template_path), template_img)
        
        # Create screen without template
        screen_img = np.zeros((200, 200, 3), dtype=np.uint8)
        mock_screenshot.return_value = screen_img
        
        with patch('src.vision.template_matcher.TEMPLATES_DIR', str(tmp_path)):
            found, score, location = template_matcher.match_template("button.png", threshold=0.9)
            assert found is False
    
    def test_find_template_position_success(self, tmp_path):
        """Test finding template position successfully"""
        template_path = tmp_path / "button.png"
        template_img = np.ones((50, 50, 3), dtype=np.uint8) * 255
        cv2.imwrite(str(template_path), template_img)
        
        screen_img = np.zeros((200, 200, 3), dtype=np.uint8)
        screen_img[50:100, 50:100] = template_img
        
        with patch('src.vision.template_matcher.TEMPLATES_DIR', str(tmp_path)):
            with patch('src.vision.template_matcher.screenshot_handler.screenshot_cv', return_value=screen_img):
                position = template_matcher.find_template_position("button.png", threshold=0.5)
                assert position is not None
                assert isinstance(position, tuple)
                assert len(position) == 2


class TestScreenshotHandler:
    """Tests for screenshot capture functionality"""
    
    @patch('PIL.ImageGrab.grab')
    def test_screenshot_cv(self, mock_grab):
        """Test screenshot capture in OpenCV format"""
        # Create a mock PIL image
        mock_image = Image.new('RGB', (1920, 1080), color='red')
        mock_grab.return_value = mock_image
        
        result = screenshot_handler.screenshot_cv()
        
        assert result is not None
        assert isinstance(result, np.ndarray)
        assert len(result.shape) == 3  # BGR image
    
    @patch('pyautogui.screenshot')
    def test_screenshot_full_screen(self, mock_screenshot):
        """Test full screen screenshot"""
        mock_image = Image.new('RGB', (1920, 1080))
        mock_screenshot.return_value = mock_image
        
        result = screenshot_handler.screenshot()
        assert result is not None
        mock_screenshot.assert_called_once()
    
    @patch('pyautogui.screenshot')
    def test_screenshot_region(self, mock_screenshot):
        """Test region screenshot"""
        mock_image = Image.new('RGB', (100, 100))
        mock_screenshot.return_value = mock_image
        
        result = screenshot_handler.screenshot(region=(0, 0, 100, 100))
        assert result is not None
        mock_screenshot.assert_called_once_with(region=(0, 0, 100, 100))
    
    @patch('PIL.ImageGrab.grab')
    def test_screenshot_region_cv(self, mock_grab):
        """Test region screenshot in OpenCV format"""
        mock_image = Image.new('RGB', (100, 100))
        mock_grab.return_value = mock_image
        
        result = screenshot_handler.screenshot_region((0, 0, 100, 100))
        assert result is not None
        assert isinstance(result, np.ndarray)


class TestOCREngine:
    """Tests for OCR functionality"""
    
    @patch('pyautogui.screenshot')
    @patch('pytesseract.image_to_string')
    def test_read_text_from_region(self, mock_ocr, mock_screenshot):
        """Test reading text from a region"""
        mock_image = Image.new('RGB', (100, 50))
        mock_screenshot.return_value = mock_image
        mock_ocr.return_value = "Test Text"
        
        result = ocr_engine.read_text_from_region((0, 0, 100, 50))
        assert result == "Test Text"
    
    @patch('pyautogui.screenshot')
    @patch('pytesseract.image_to_string')
    def test_extract_number_from_region(self, mock_ocr, mock_screenshot):
        """Test extracting a number from a region"""
        mock_image = Image.new('RGB', (50, 30))
        mock_screenshot.return_value = mock_image
        mock_ocr.return_value = "42"
        
        result = ocr_engine.extract_number_from_region((0, 0, 50, 30))
        assert result == 42
    
    @patch('pyautogui.screenshot')
    @patch('pytesseract.image_to_string')
    def test_extract_number_invalid(self, mock_ocr, mock_screenshot):
        """Test extracting number with invalid text"""
        mock_image = Image.new('RGB', (50, 30))
        mock_screenshot.return_value = mock_image
        mock_ocr.return_value = "abc"
        
        result = ocr_engine.extract_number_from_region((0, 0, 50, 30))
        assert result is None
    
    @patch('pyautogui.screenshot')
    @patch('pytesseract.image_to_string')
    def test_extract_progress_from_region(self, mock_ocr, mock_screenshot):
        """Test extracting progress value"""
        mock_image = Image.new('RGB', (17, 13))
        mock_screenshot.return_value = mock_image
        mock_ocr.return_value = "75"
        
        result = ocr_engine.extract_progress_from_region((1089, 59, 17, 13))
        assert result == 75
        assert 0 <= result <= 100
    
    @patch('pyautogui.screenshot')
    @patch('pytesseract.image_to_string')
    def test_extract_progress_caps_at_100(self, mock_ocr, mock_screenshot):
        """Test that progress is capped at 100"""
        mock_image = Image.new('RGB', (17, 13))
        mock_screenshot.return_value = mock_image
        mock_ocr.return_value = "150"
        
        result = ocr_engine.extract_progress_from_region((1089, 59, 17, 13))
        assert result == 100
    
    @patch('pyautogui.screenshot')
    @patch('pytesseract.image_to_string')
    def test_extract_text_from_region(self, mock_ocr, mock_screenshot):
        """Test extracting general text from region"""
        mock_image = Image.new('RGB', (200, 50))
        mock_screenshot.return_value = mock_image
        mock_ocr.return_value = "Sample Text"
        
        result = ocr_engine.extract_text_from_region((0, 0, 200, 50))
        assert result == "Sample Text"


class TestImageProcessor:
    """Tests for image processing utilities"""
    
    def test_preprocess_for_ocr_grayscale(self):
        """Test preprocessing grayscale image for OCR"""
        gray_image = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        result = image_processor.preprocess_for_ocr(gray_image)
        
        assert result is not None
        assert isinstance(result, np.ndarray)
        assert len(result.shape) == 2  # Grayscale
    
    def test_preprocess_for_ocr_bgr(self):
        """Test preprocessing BGR image for OCR"""
        bgr_image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        result = image_processor.preprocess_for_ocr(bgr_image)
        
        assert result is not None
        assert isinstance(result, np.ndarray)
        assert len(result.shape) == 2  # Converted to grayscale
    
    def test_apply_threshold_otsu(self):
        """Test Otsu thresholding"""
        gray_image = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        result = image_processor.apply_threshold(gray_image, method='otsu')
        
        assert result is not None
        assert np.all((result == 0) | (result == 255))  # Binary image
    
    def test_apply_threshold_binary(self):
        """Test binary thresholding"""
        gray_image = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        result = image_processor.apply_threshold(gray_image, method='binary', threshold_value=127)
        
        assert result is not None
        assert np.all((result == 0) | (result == 255))
    
    def test_apply_threshold_adaptive(self):
        """Test adaptive thresholding"""
        gray_image = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        result = image_processor.apply_threshold(gray_image, method='adaptive')
        
        assert result is not None
        assert np.all((result == 0) | (result == 255))
    
    def test_resize_image_scale_factor(self):
        """Test resizing image with scale factor"""
        image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        result = image_processor.resize_image(image, scale_factor=2.0)
        
        assert result.shape[0] == 200
        assert result.shape[1] == 200
    
    def test_resize_image_target_size(self):
        """Test resizing image to target size"""
        image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        result = image_processor.resize_image(image, target_size=(150, 150))
        
        assert result.shape[0] == 150
        assert result.shape[1] == 150
    
    def test_convert_bgra_to_bgr(self):
        """Test converting BGRA to BGR"""
        bgra_image = np.random.randint(0, 255, (100, 100, 4), dtype=np.uint8)
        result = image_processor.convert_bgra_to_bgr(bgra_image)
        
        assert result.shape[2] == 3  # BGR has 3 channels
    
    def test_enhance_contrast(self):
        """Test contrast enhancement"""
        image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        result = image_processor.enhance_contrast(image, alpha=1.5)
        
        assert result is not None
        assert result.shape == image.shape
    
    def test_apply_gaussian_blur(self):
        """Test Gaussian blur"""
        image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        result = image_processor.apply_gaussian_blur(image)
        
        assert result is not None
        assert result.shape == image.shape
    
    def test_apply_morphological_operations(self):
        """Test morphological operations"""
        binary_image = np.random.randint(0, 2, (100, 100), dtype=np.uint8) * 255
        
        for operation in ['closing', 'opening', 'erosion', 'dilation']:
            result = image_processor.apply_morphological_operations(binary_image, operation=operation)
            assert result is not None
            assert result.shape == binary_image.shape


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
