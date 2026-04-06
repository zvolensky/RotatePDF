"""
Refactored RotatePDF module with testable functions.
This module contains the core logic extracted from the main script for better testability.
"""

import os
import logging
import re
import traceback
import subprocess
from typing import Tuple, Optional

from pdf2image import convert_from_path
from PyPDF2 import PdfReader, PdfWriter
import pytesseract


def validate_input_file(input_pdf_path: str) -> None:
    """Validate that the input PDF file exists."""
    if not os.path.isfile(input_pdf_path):
        raise FileNotFoundError(f"Input file not found: {input_pdf_path}")


def generate_output_paths(input_pdf_path: str, output_folder: str, log_folder: str) -> Tuple[str, str]:
    """Generate output PDF and log file paths."""
    input_basename = os.path.basename(input_pdf_path)
    output_pdf_path = os.path.join(output_folder, input_basename)
    log_file_path = os.path.join(log_folder, os.path.splitext(input_basename)[0] + ".log")
    return output_pdf_path, log_file_path


def setup_logging(log_file_path: str) -> logging.Logger:
    """Set up logging configuration."""
    logger = logging.getLogger("RotatePDF")
    logger.setLevel(logging.INFO)

    # Remove any existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Create file handler
    file_handler = logging.FileHandler(log_file_path, mode="w", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def extract_rotate_angle(osd_output: str) -> int:
    """Extract rotation angle from Tesseract OSD output."""
    match = re.search(r"Rotate:\s+(\d+)", osd_output)
    return int(match.group(1)) if match else 0


def detect_rotation_angle(image) -> int:
    """Detect rotation angle for a single page image using OCR."""
    try:
        osd_output = pytesseract.image_to_osd(image)
        return extract_rotate_angle(osd_output)
    except pytesseract.TesseractError:
        return 0  # Default to no rotation on error


def process_pdf_pages(reader: PdfReader, pages_images, logger: logging.Logger) -> PdfWriter:
    """Process PDF pages, detect rotation, and create output writer."""
    writer = PdfWriter()
    total_pages_pdf = len(reader.pages)
    total_pages_images = len(pages_images)

    if total_pages_pdf != total_pages_images:
        logger.warning("Number of pages in PDF and images do not match!")

    for i in range(total_pages_pdf):
        page = reader.pages[i]
        page_num = i + 1
        image = pages_images[i]

        rotate_angle = detect_rotation_angle(image)
        logger.info(f"Page {page_num}: OCR output suggests 'Rotate: {rotate_angle}' degrees.")

        if rotate_angle != 0:
            logger.info(f"Page {page_num} requires rotation. Rotating {rotate_angle}° clockwise to correct orientation.")
            page.rotate(rotate_angle)
            action = f"Rotated {rotate_angle}°"
        else:
            logger.info(f"Page {page_num} appears correctly oriented. No rotation needed.")
            action = "Not rotated"

        writer.add_page(page)
        logger.info(f"Processed page {page_num}: {action}.")

    return writer


def save_pdf(writer: PdfWriter, output_path: str, logger: logging.Logger) -> None:
    """Save the processed PDF to disk."""
    logger.info(f"Saving modified PDF to: {output_path}")
    with open(output_path, "wb") as out_file:
        writer.write(out_file)
    logger.info("Rotated PDF processing complete!")
    logger.info(f"Output saved to: {output_path}")


def add_ocr_layer(output_pdf_path: str, logger: logging.Logger) -> None:
    """Add OCR text layer to make PDF searchable using OCRmyPDF."""
    logger.info("Running OCRmyPDF to add a hidden text layer and make the PDF searchable...")

    # Define a temporary file for OCRmyPDF processing
    output_dir = os.path.dirname(output_pdf_path)
    basename = os.path.splitext(os.path.basename(output_pdf_path))[0]
    temp_output_pdf = os.path.join(output_dir, f"{basename}_ocr.pdf")

    try:
        subprocess.run([
            "ocrmypdf", "--force-ocr", "--deskew",
            output_pdf_path, temp_output_pdf
        ], check=True)
        # Replace the original output with the OCR-processed file
        os.replace(temp_output_pdf, output_pdf_path)
        logger.info("OCRmyPDF processing complete. The output PDF is now searchable.")
    except subprocess.CalledProcessError as ocrmypdf_error:
        logger.error(f"OCRmyPDF failed: {ocrmypdf_error}")
        raise


def process_pdf(input_pdf_path: str,
                output_folder: str = r"C:\Users\Thoma\Documents\Add to Evernote",
                log_folder: str = r"C:\Users\Thoma\Documents\Scan To Evernote",
                poppler_path: str = r"C:\Program Files\poppler-24.08.0\library\bin",
                tesseract_cmd: str = r"C:\Program Files\Tesseract-OCR\tesseract.exe") -> None:
    """
    Main function to process a PDF file with OCR-based rotation detection.

    Args:
        input_pdf_path: Path to input PDF file
        output_folder: Directory to save processed PDF
        log_folder: Directory to save log files
        poppler_path: Path to Poppler binaries
        tesseract_cmd: Path to Tesseract executable
    """
    # Configure external tools
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    # Validate input
    validate_input_file(input_pdf_path)

    # Generate paths
    output_pdf_path, log_file_path = generate_output_paths(input_pdf_path, output_folder, log_folder)

    # Setup logging
    logger = setup_logging(log_file_path)

    logger.info("Starting OCR-based orientation detection and rotation script")
    logger.info(f"Input file: {input_pdf_path}")
    logger.info(f"Output file: {output_pdf_path}")
    logger.info(f"Log file: {log_file_path}")

    try:
        # Convert PDF to images
        logger.info("Converting PDF pages to images using pdf2image...")
        pages_images = convert_from_path(input_pdf_path, poppler_path=poppler_path)
        total_pages_images = len(pages_images)
        logger.info(f"Converted {total_pages_images} pages to images.")

        # Read PDF
        reader = PdfReader(input_pdf_path)

        # Process pages
        writer = process_pdf_pages(reader, pages_images, logger)

        # Save processed PDF
        save_pdf(writer, output_pdf_path, logger)

        # Add OCR layer
        add_ocr_layer(output_pdf_path, logger)

    except Exception as e:
        logger.error(f"ERROR: {str(e)}")
        logger.error(traceback.format_exc())
        raise</content>
<parameter name="filePath">c:\Users\Thoma\Documents\Python Scripts\RotatePDF\rotatepdf_module.py