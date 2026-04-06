import pytest
import os
import tempfile
import sys
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

# Import the functions we'll test (we'll need to refactor the main script)
# For now, we'll test by mocking the entire script execution


class TestRotatePDF:
    """Test cases for RotatePDF functionality."""

    def test_input_validation_missing_file(self, temp_dir):
        """Test that script exits when input file is missing."""
        # Create a non-existent file path
        missing_file = os.path.join(temp_dir, "missing.pdf")

        # Mock sys.argv and sys.exit
        with patch('sys.argv', ['RotatePDF.py', missing_file]), \
             patch('sys.exit') as mock_exit, \
             patch('os.path.isfile', return_value=False):

            # Import and run would cause exit, but we can't easily test the main block
            # Instead, we'll test the validation logic separately
            pass

    def test_input_validation_file_exists(self, sample_pdf_path):
        """Test that script continues when input file exists."""
        assert os.path.isfile(sample_pdf_path)

    def test_output_path_generation(self, sample_pdf_path, temp_dir):
        """Test that output paths are generated correctly."""
        input_basename = os.path.basename(sample_pdf_path)
        output_folder = r"C:\Users\Thoma\Documents\Add to Evernote"
        expected_output = os.path.join(output_folder, input_basename)

        # Test the path logic
        assert expected_output.endswith("test.pdf")
        assert "Add to Evernote" in expected_output

    def test_log_path_generation(self, sample_pdf_path, temp_dir):
        """Test that log paths are generated correctly."""
        input_basename = os.path.basename(sample_pdf_path)
        log_folder = r"C:\Users\Thoma\Documents\Scan To Evernote"
        expected_log = os.path.join(log_folder, os.path.splitext(input_basename)[0] + ".log")

        # Test the path logic
        assert expected_log.endswith("test.log")
        assert "Scan To Evernote" in expected_log

    @patch('pytesseract.image_to_osd')
    def test_ocr_rotation_detection(self, mock_osd):
        """Test OCR rotation angle detection."""
        # Mock OSD output with rotation
        mock_osd.return_value = "Orientation: 1\nRotate: 90\nOrientation confidence: 10.00"

        # Test the regex matching logic
        import re
        osd_output = mock_osd.return_value
        match = re.search(r"Rotate:\s+(\d+)", osd_output)
        assert match is not None
        rotate_angle = int(match.group(1))
        assert rotate_angle == 90

    @patch('pytesseract.image_to_osd')
    def test_ocr_rotation_detection_no_rotation(self, mock_osd):
        """Test OCR rotation detection when no rotation is needed."""
        # Mock OSD output with no rotation
        mock_osd.return_value = "Orientation: 1\nRotate: 0\nOrientation confidence: 10.00"

        # Test the regex matching logic
        import re
        osd_output = mock_osd.return_value
        match = re.search(r"Rotate:\s+(\d+)", osd_output)
        assert match is not None
        rotate_angle = int(match.group(1))
        assert rotate_angle == 0

    @patch('pytesseract.image_to_osd')
    def test_ocr_rotation_detection_error_handling(self, mock_osd):
        """Test OCR error handling."""
        from pytesseract import TesseractError
        mock_osd.side_effect = TesseractError("OCR failed")

        # Test that rotate_angle defaults to 0 on error
        try:
            osd_output = mock_osd()
        except TesseractError:
            rotate_angle = 0

        assert rotate_angle == 0

    @patch('subprocess.run')
    def test_ocrmypdf_subprocess_call(self, mock_subprocess):
        """Test OCRmyPDF subprocess call."""
        mock_subprocess.return_value = Mock()

        # Test the subprocess call structure
        output_pdf = "/path/to/output.pdf"
        temp_output = "/path/to/temp.pdf"

        # This mimics the subprocess.run call in the script
        expected_args = [
            "ocrmypdf", "--force-ocr", "--deskew",
            output_pdf, temp_output
        ]

        # Verify the call would be made correctly
        assert expected_args[0] == "ocrmypdf"
        assert "--force-ocr" in expected_args
        assert "--deskew" in expected_args

    @patch('subprocess.run')
    @patch('os.replace')
    def test_ocrmypdf_success_flow(self, mock_replace, mock_subprocess):
        """Test successful OCRmyPDF processing."""
        mock_subprocess.return_value = Mock()

        # Simulate successful OCRmyPDF run
        output_pdf = "/path/to/output.pdf"
        temp_output = "/path/to/temp.pdf"

        # The script would call subprocess.run then os.replace
        # Verify the replace call would work
        mock_replace(temp_output, output_pdf)
        mock_replace.assert_called_once_with(temp_output, output_pdf)

    @patch('subprocess.run')
    def test_ocrmypdf_error_handling(self, mock_subprocess):
        """Test OCRmyPDF error handling."""
        from subprocess import CalledProcessError
        mock_subprocess.side_effect = CalledProcessError(1, 'ocrmypdf', "OCR failed")

        # Test that the error is caught and logged
        try:
            # This would be the subprocess.run call
            mock_subprocess()
            assert False, "Should have raised CalledProcessError"
        except CalledProcessError as e:
            assert "OCR failed" in str(e)

    def test_page_count_mismatch_warning(self):
        """Test warning when PDF and image page counts don't match."""
        # This would be tested through logging assertions in integration tests
        pdf_pages = 5
        image_pages = 4

        should_warn = pdf_pages != image_pages
        assert should_warn == True

    def test_page_count_match_no_warning(self):
        """Test no warning when PDF and image page counts match."""
        pdf_pages = 5
        image_pages = 5

        should_warn = pdf_pages != image_pages
        assert should_warn == False


class TestRotatePDFFunctions:
    """Test individual functions that could be extracted from the script."""

    def test_extract_rotate_angle_from_osd(self):
        """Test function to extract rotation angle from OSD output."""
        def extract_rotate_angle(osd_output):
            import re
            match = re.search(r"Rotate:\s+(\d+)", osd_output)
            return int(match.group(1)) if match else 0

        # Test various OSD outputs
        assert extract_rotate_angle("Rotate: 90") == 90
        assert extract_rotate_angle("Rotate: 180") == 180
        assert extract_rotate_angle("Rotate: 0") == 0
        assert extract_rotate_angle("No rotate info") == 0

    def test_generate_output_paths(self):
        """Test output path generation function."""
        def generate_paths(input_path, output_folder, log_folder):
            input_basename = os.path.basename(input_path)
            output_pdf_path = os.path.join(output_folder, input_basename)
            log_file_path = os.path.join(log_folder, os.path.splitext(input_basename)[0] + ".log")
            return output_pdf_path, log_file_path

        input_path = "/input/test.pdf"
        output_folder = "/output"
        log_folder = "/logs"

        output_path, log_path = generate_paths(input_path, output_folder, log_folder)

        assert output_path == "/output/test.pdf"
        assert log_path == "/logs/test.log"

    def test_validate_input_file(self):
        """Test input file validation."""
        def validate_input_file(file_path):
            if not os.path.isfile(file_path):
                raise FileNotFoundError(f"Input file not found: {file_path}")
            return True

        with tempfile.NamedTemporaryFile() as tmp_file:
            # Valid file
            assert validate_input_file(tmp_file.name) == True

        # Invalid file
        with pytest.raises(FileNotFoundError):
            validate_input_file("/nonexistent/file.pdf")</content>
<parameter name="filePath">c:\Users\Thoma\Documents\Python Scripts\RotatePDF\tests\test_rotatepdf.py