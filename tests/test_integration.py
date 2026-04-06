import pytest
import os
import tempfile
from unittest.mock import Mock, patch
from pathlib import Path


class TestIntegration:
    """Integration tests for the complete RotatePDF workflow."""

    @patch('pdf2image.convert_from_path')
    @patch('PyPDF2.PdfReader')
    @patch('PyPDF2.PdfWriter')
    @patch('pytesseract.image_to_osd')
    @patch('subprocess.run')
    @patch('os.replace')
    def test_full_pdf_processing_workflow(self, mock_replace, mock_subprocess,
                                        mock_osd, mock_writer_class,
                                        mock_reader_class, mock_convert,
                                        temp_dir):
        """Test the complete PDF processing workflow with mocked dependencies."""

        # Setup mocks
        mock_convert.return_value = [Mock()]  # One image

        mock_reader = Mock()
        mock_page = Mock()
        mock_reader.pages = [mock_page]
        mock_reader_class.return_value = mock_reader

        mock_writer = Mock()
        mock_writer_class.return_value = mock_writer

        mock_osd.return_value = "Rotate: 90"  # Page needs 90 degree rotation

        mock_subprocess.return_value = Mock()  # OCRmyPDF succeeds

        # Create test input file
        input_pdf = os.path.join(temp_dir, "test.pdf")
        with open(input_pdf, "wb") as f:
            f.write(b"dummy pdf content")

        # Import and run the main processing function
        from rotatepdf_module import process_pdf

        output_dir = os.path.join(temp_dir, "output")
        log_dir = os.path.join(temp_dir, "logs")
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(log_dir, exist_ok=True)

        # Process the PDF
        process_pdf(input_pdf, output_dir, log_dir)

        # Verify the workflow
        mock_convert.assert_called_once()  # PDF converted to images
        mock_reader_class.assert_called_once()  # PDF reader created
        mock_osd.assert_called_once()  # OCR performed
        mock_page.rotate.assert_called_once_with(90)  # Page rotated
        mock_writer.add_page.assert_called_once()  # Page added to writer
        mock_writer.write.assert_called_once()  # PDF saved
        mock_subprocess.assert_called_once()  # OCRmyPDF called
        mock_replace.assert_called_once()  # Temp file replaced

        # Check output files exist
        expected_output = os.path.join(output_dir, "test.pdf")
        expected_log = os.path.join(log_dir, "test.log")

        assert os.path.exists(expected_output)
        assert os.path.exists(expected_log)

        # Check log content
        with open(expected_log, 'r') as f:
            log_content = f.read()
            assert "Starting OCR-based orientation detection" in log_content
            assert "Rotate: 90" in log_content
            assert "Rotated 90°" in log_content
            assert "OCRmyPDF processing complete" in log_content

    @patch('pdf2image.convert_from_path')
    @patch('PyPDF2.PdfReader')
    @patch('PyPDF2.PdfWriter')
    @patch('pytesseract.image_to_osd')
    @patch('subprocess.run')
    def test_processing_with_no_rotation_needed(self, mock_subprocess, mock_osd,
                                              mock_writer_class, mock_reader_class,
                                              mock_convert, temp_dir):
        """Test processing when no rotation is needed."""

        # Setup mocks for no rotation
        mock_convert.return_value = [Mock()]
        mock_reader = Mock()
        mock_page = Mock()
        mock_reader.pages = [mock_page]
        mock_reader_class.return_value = mock_reader
        mock_writer = Mock()
        mock_writer_class.return_value = mock_writer
        mock_osd.return_value = "Rotate: 0"  # No rotation needed
        mock_subprocess.return_value = Mock()

        # Create test input
        input_pdf = os.path.join(temp_dir, "test.pdf")
        with open(input_pdf, "wb") as f:
            f.write(b"dummy pdf content")

        from rotatepdf_module import process_pdf

        output_dir = os.path.join(temp_dir, "output")
        log_dir = os.path.join(temp_dir, "logs")
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(log_dir, exist_ok=True)

        # Process
        process_pdf(input_pdf, output_dir, log_dir)

        # Verify no rotation occurred
        mock_page.rotate.assert_not_called()

        # Check log
        expected_log = os.path.join(log_dir, "test.log")
        with open(expected_log, 'r') as f:
            log_content = f.read()
            assert "No rotation needed" in log_content

    @patch('pdf2image.convert_from_path')
    @patch('PyPDF2.PdfReader')
    @patch('PyPDF2.PdfWriter')
    @patch('pytesseract.image_to_osd')
    @patch('subprocess.run')
    def test_ocrmypdf_failure_handling(self, mock_subprocess, mock_osd,
                                     mock_writer_class, mock_reader_class,
                                     mock_convert, temp_dir):
        """Test handling of OCRmyPDF failure."""

        from subprocess import CalledProcessError

        # Setup mocks
        mock_convert.return_value = [Mock()]
        mock_reader = Mock()
        mock_page = Mock()
        mock_reader.pages = [mock_page]
        mock_reader_class.return_value = mock_reader
        mock_writer = Mock()
        mock_writer_class.return_value = mock_writer
        mock_osd.return_value = "Rotate: 0"
        mock_subprocess.side_effect = CalledProcessError(1, 'ocrmypdf', 'OCR failed')

        # Create test input
        input_pdf = os.path.join(temp_dir, "test.pdf")
        with open(input_pdf, "wb") as f:
            f.write(b"dummy pdf content")

        from rotatepdf_module import process_pdf

        output_dir = os.path.join(temp_dir, "output")
        log_dir = os.path.join(temp_dir, "logs")
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(log_dir, exist_ok=True)

        # Process should complete but with OCR failure logged
        process_pdf(input_pdf, output_dir, log_dir)

        # Check that processing continued despite OCR failure
        mock_writer.write.assert_called_once()

        # Check log contains error
        expected_log = os.path.join(log_dir, "test.log")
        with open(expected_log, 'r') as f:
            log_content = f.read()
            assert "OCRmyPDF failed" in log_content

    def test_script_execution_with_missing_file(self, temp_dir):
        """Test that script exits gracefully with missing input file."""
        from rotatepdf_module import process_pdf

        missing_file = os.path.join(temp_dir, "missing.pdf")

        with pytest.raises(FileNotFoundError, match="Input file not found"):
            process_pdf(missing_file)</content>
<parameter name="filePath">c:\Users\Thoma\Documents\Python Scripts\RotatePDF\tests\test_integration.py