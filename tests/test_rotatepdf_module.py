import pytest
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock
from rotatepdf_module import (
    validate_input_file,
    generate_output_paths,
    setup_logging,
    extract_rotate_angle,
    detect_rotation_angle,
    process_pdf_pages,
    save_pdf,
    add_ocr_layer,
    process_pdf
)


class TestValidateInputFile:
    """Test input file validation."""

    def test_valid_file(self, sample_pdf_path):
        """Test validation passes for existing file."""
        # Should not raise exception
        validate_input_file(sample_pdf_path)

    def test_missing_file(self):
        """Test validation raises error for missing file."""
        with pytest.raises(FileNotFoundError, match="Input file not found"):
            validate_input_file("/nonexistent/file.pdf")


class TestGenerateOutputPaths:
    """Test output path generation."""

    def test_path_generation(self):
        """Test correct path generation."""
        input_path = "/input/test.pdf"
        output_folder = "/output"
        log_folder = "/logs"

        output_path, log_path = generate_output_paths(input_path, output_folder, log_folder)

        assert output_path == "/output/test.pdf"
        assert log_path == "/logs/test.log"

    def test_path_generation_with_spaces(self):
        """Test path generation with spaces in filename."""
        input_path = "/input/test file.pdf"
        output_folder = "/output"
        log_folder = "/logs"

        output_path, log_path = generate_output_paths(input_path, output_folder, log_folder)

        assert output_path == "/output/test file.pdf"
        assert log_path == "/logs/test file.log"


class TestSetupLogging:
    """Test logging setup."""

    def test_logger_creation(self, temp_dir):
        """Test logger is created with correct configuration."""
        log_path = os.path.join(temp_dir, "test.log")

        logger = setup_logging(log_path)

        assert logger.name == "RotatePDF"
        assert logger.level == 20  # INFO level
        assert len(logger.handlers) == 1
        assert isinstance(logger.handlers[0], logging.FileHandler)

    def test_logger_file_output(self, temp_dir):
        """Test logger writes to file."""
        log_path = os.path.join(temp_dir, "test.log")

        logger = setup_logging(log_path)
        logger.info("Test message")

        with open(log_path, 'r') as f:
            content = f.read()
            assert "Test message" in content


class TestExtractRotateAngle:
    """Test rotation angle extraction from OSD output."""

    def test_extract_90_degrees(self):
        """Test extraction of 90 degree rotation."""
        osd = "Orientation: 1\nRotate: 90\nOrientation confidence: 10.00"
        assert extract_rotate_angle(osd) == 90

    def test_extract_180_degrees(self):
        """Test extraction of 180 degree rotation."""
        osd = "Rotate: 180"
        assert extract_rotate_angle(osd) == 180

    def test_extract_0_degrees(self):
        """Test extraction of 0 degree rotation."""
        osd = "Rotate: 0"
        assert extract_rotate_angle(osd) == 0

    def test_extract_no_match(self):
        """Test extraction when no rotation info found."""
        osd = "No rotation information"
        assert extract_rotate_angle(osd) == 0

    def test_extract_malformed(self):
        """Test extraction with malformed OSD output."""
        osd = "Rotate: abc"
        # Should not match and return 0
        assert extract_rotate_angle(osd) == 0


class TestDetectRotationAngle:
    """Test rotation angle detection."""

    @patch('rotatepdf_module.pytesseract.image_to_osd')
    def test_successful_detection(self, mock_osd):
        """Test successful rotation detection."""
        mock_osd.return_value = "Rotate: 90"

        mock_image = Mock()
        angle = detect_rotation_angle(mock_image)

        assert angle == 90
        mock_osd.assert_called_once_with(mock_image)

    @patch('rotatepdf_module.pytesseract.image_to_osd')
    def test_detection_error(self, mock_osd):
        """Test error handling in rotation detection."""
        from pytesseract import TesseractError
        mock_osd.side_effect = TesseractError("OCR failed")

        mock_image = Mock()
        angle = detect_rotation_angle(mock_image)

        assert angle == 0  # Should default to 0 on error


class TestProcessPdfPages:
    """Test PDF page processing."""

    @patch('rotatepdf_module.detect_rotation_angle')
    def test_page_processing_no_rotation(self, mock_detect, mock_logger):
        """Test processing pages that don't need rotation."""
        mock_detect.return_value = 0

        # Create mock PDF reader with one page
        mock_reader = Mock()
        mock_page = Mock()
        mock_reader.pages = [mock_page]

        # Create mock images
        mock_images = [Mock()]

        writer = process_pdf_pages(mock_reader, mock_images, mock_logger)

        # Verify page was added without rotation
        mock_page.rotate.assert_not_called()
        # Writer should have the page added
        assert writer.add_page.called

    @patch('rotatepdf_module.detect_rotation_angle')
    def test_page_processing_with_rotation(self, mock_detect, mock_logger):
        """Test processing pages that need rotation."""
        mock_detect.return_value = 90

        # Create mock PDF reader with one page
        mock_reader = Mock()
        mock_page = Mock()
        mock_reader.pages = [mock_page]

        # Create mock images
        mock_images = [Mock()]

        writer = process_pdf_pages(mock_reader, mock_images, mock_logger)

        # Verify page was rotated and added
        mock_page.rotate.assert_called_once_with(90)
        assert writer.add_page.called

    @patch('rotatepdf_module.detect_rotation_angle')
    def test_page_count_mismatch(self, mock_detect, mock_logger):
        """Test warning when page counts don't match."""
        mock_detect.return_value = 0

        # Create mock PDF reader with 2 pages but only 1 image
        mock_reader = Mock()
        mock_page = Mock()
        mock_reader.pages = [mock_page, mock_page]

        # Create mock images (only 1)
        mock_images = [Mock()]

        writer = process_pdf_pages(mock_reader, mock_images, mock_logger)

        # Verify warning was logged
        mock_logger.warning.assert_called_once()


class TestSavePdf:
    """Test PDF saving functionality."""

    def test_pdf_saving(self, temp_dir, mock_logger):
        """Test PDF is saved correctly."""
        from PyPDF2 import PdfWriter

        writer = PdfWriter()
        output_path = os.path.join(temp_dir, "output.pdf")

        save_pdf(writer, output_path, mock_logger)

        # Verify file was created
        assert os.path.exists(output_path)
        # Verify logging calls
        assert mock_logger.info.call_count >= 2


class TestAddOcrLayer:
    """Test OCR layer addition."""

    @patch('rotatepdf_module.subprocess.run')
    @patch('rotatepdf_module.os.replace')
    def test_ocr_success(self, mock_replace, mock_subprocess, mock_logger):
        """Test successful OCR layer addition."""
        mock_subprocess.return_value = Mock()

        output_path = "/path/to/output.pdf"

        add_ocr_layer(output_path, mock_logger)

        # Verify subprocess was called
        mock_subprocess.assert_called_once()
        args, kwargs = mock_subprocess.call_args
        assert args[0][0] == "ocrmypdf"
        assert "--force-ocr" in args[0]
        assert "--deskew" in args[0]

        # Verify file replacement
        mock_replace.assert_called_once()

    @patch('rotatepdf_module.subprocess.run')
    def test_ocr_failure(self, mock_subprocess, mock_logger):
        """Test OCR layer addition failure."""
        from subprocess import CalledProcessError
        mock_subprocess.side_effect = CalledProcessError(1, 'ocrmypdf', 'OCR failed')

        output_path = "/path/to/output.pdf"

        with pytest.raises(CalledProcessError):
            add_ocr_layer(output_path, mock_logger)


class TestProcessPdf:
    """Test main PDF processing function."""

    @patch('rotatepdf_module.convert_from_path')
    @patch('rotatepdf_module.PdfReader')
    @patch('rotatepdf_module.process_pdf_pages')
    @patch('rotatepdf_module.save_pdf')
    @patch('rotatepdf_module.add_ocr_layer')
    @patch('rotatepdf_module.validate_input_file')
    @patch('rotatepdf_module.generate_output_paths')
    @patch('rotatepdf_module.setup_logging')
    def test_full_processing_flow(self, mock_setup_logging, mock_generate_paths,
                                mock_validate, mock_add_ocr, mock_save_pdf,
                                mock_process_pages, mock_reader, mock_convert):
        """Test the complete PDF processing flow."""
        # Setup mocks
        mock_logger = Mock()
        mock_setup_logging.return_value = mock_logger
        mock_generate_paths.return_value = ("/output/test.pdf", "/logs/test.log")
        mock_convert.return_value = [Mock()]  # One mock image
        mock_reader_instance = Mock()
        mock_reader.return_value = mock_reader_instance
        mock_reader_instance.pages = [Mock()]
        mock_writer = Mock()
        mock_process_pages.return_value = mock_writer

        # Test processing
        input_path = "/input/test.pdf"
        process_pdf(input_path)

        # Verify all steps were called
        mock_validate.assert_called_once_with(input_path)
        mock_generate_paths.assert_called_once()
        mock_setup_logging.assert_called_once()
        mock_convert.assert_called_once()
        mock_process_pages.assert_called_once()
        mock_save_pdf.assert_called_once()
        mock_add_ocr.assert_called_once()

    @patch('rotatepdf_module.validate_input_file')
    def test_processing_validation_failure(self, mock_validate):
        """Test processing stops on validation failure."""
        mock_validate.side_effect = FileNotFoundError("File not found")

        with pytest.raises(FileNotFoundError):
            process_pdf("/nonexistent/file.pdf")</content>
<parameter name="filePath">c:\Users\Thoma\Documents\Python Scripts\RotatePDF\tests\test_rotatepdf_module.py