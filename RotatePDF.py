# RotatePDF.py
# 
# Purpose:
#   This script processes a scanned PDF file using OCR (via Tesseract) to determine the orientation
#   of each page. Pages that require rotation are rotated to portrait orientation.
#   After rotation, OCRmyPDF is used to add a hidden OCR text layer to the PDF, making it searchable.
#
# Input:
#   - The script receives the input PDF file path as a command-line argument.
#     Example usage:
#         python RotatePDF.py "C:\Users\Thoma\Documents\Scan To Evernote\Test.pdf"
#
# Output:
#   - The output (searchable) PDF is written to: "C:\Users\Thoma\Documents\Add to Evernote"
#     using the same file name as the input.
#   - A log file (with the same base name and a .log extension) is created in:
#         "C:\Users\Thoma\Documents\Scan To Evernote"
#
# Requirements:
#   - Python packages: pdf2image, pytesseract, PyPDF2, ocrmypdf
#   - External tools:
#       * Poppler (poppler_path must be set to its bin directory)
#       * Tesseract OCR (tesseract_cmd must be set to its executable path)
#       * OCRmyPDF and Ghostscript

import sys
import os
import logging
import re
import traceback
import subprocess

from pdf2image import convert_from_path
from PyPDF2 import PdfReader, PdfWriter
import pytesseract

# --- Configuration ---
# 1. Get the input PDF file from the command-line parameter.
if len(sys.argv) < 2:
    sys.exit("Usage: python RotatePDF.py <input_pdf_file>")

input_pdf_path = sys.argv[1]

# Check that the input file exists.
if not os.path.isfile(input_pdf_path):
    sys.exit(f"Input file not found: {input_pdf_path}")

# 2. Define output PDF file path: same file name, in "Add to Evernote" folder.
output_folder = r"C:\Users\Thoma\Documents\Add to Evernote"
input_basename = os.path.basename(input_pdf_path)
output_pdf_path = os.path.join(output_folder, input_basename)

# 3. Define log file path: same base name with .log extension in "Scan To Evernote" folder.
log_folder = r"C:\Users\Thoma\Documents\Scan To Evernote"
log_file_path = os.path.join(log_folder, os.path.splitext(input_basename)[0] + ".log")

# Poppler path for pdf2image (update if necessary)
poppler_path = r"C:\Program Files\poppler-24.08.0\library\bin"
# Specify Tesseract executable path if needed (update if necessary)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# --- Set up logging ---
logger = logging.getLogger("RotatePDF")
logger.setLevel(logging.INFO)
# Create only a file handler; no console output.
file_handler = logging.FileHandler(log_file_path, mode="w", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

logger.info("Starting OCR-based orientation detection and rotation script")
logger.info(f"Input file: {input_pdf_path}")
logger.info(f"Output file: {output_pdf_path}")
logger.info(f"Log file: {log_file_path}")

try:
    logger.info("Converting PDF pages to images using pdf2image...")
    pages_images = convert_from_path(input_pdf_path, poppler_path=poppler_path)
    total_pages_images = len(pages_images)
    logger.info(f"Converted {total_pages_images} pages to images.")
    
    reader = PdfReader(input_pdf_path)
    writer = PdfWriter()
    total_pages_pdf = len(reader.pages)
    
    if total_pages_pdf != total_pages_images:
        logger.warning("Number of pages in PDF and images do not match!")
    
    for i in range(total_pages_pdf):
        page = reader.pages[i]
        page_num = i + 1
        
        image = pages_images[i]
        try:
            osd_output = pytesseract.image_to_osd(image)
            match = re.search(r"Rotate:\s+(\d+)", osd_output)
            if match:
                rotate_angle = int(match.group(1))
            else:
                rotate_angle = 0
        except pytesseract.TesseractError as e:
            logger.error(f"Page {page_num}: OCR error: {e}. Assuming no rotation needed.")
            rotate_angle = 0

        logger.info(f"Page {page_num}: OCR output suggests 'Rotate: {rotate_angle}' degrees.")
        
        if rotate_angle != 0:
            logger.info(f"Page {page_num} requires rotation. Rotating {rotate_angle}° clockwise to correct orientation.")
            page.rotate(rotate_angle)  # Using PyPDF2's rotate() method
            action = f"Rotated {rotate_angle}°"
        else:
            logger.info(f"Page {page_num} appears correctly oriented. No rotation needed.")
            action = "Not rotated"
        
        writer.add_page(page)
        logger.info(f"Processed page {page_num}: {action}.")
    
    logger.info(f"Saving modified PDF to: {output_pdf_path}")
    with open(output_pdf_path, "wb") as out_file:
        writer.write(out_file)
    
    logger.info("Rotated PDF processing complete!")
    logger.info(f"Output saved to: {output_pdf_path}")

    # --- Make the PDF searchable using OCRmyPDF ---
    logger.info("Running OCRmyPDF to add a hidden text layer and make the PDF searchable...")
    # Define a temporary file for OCRmyPDF processing.
    temp_output_pdf = os.path.join(output_folder, os.path.splitext(input_basename)[0] + "_ocr.pdf")
    
    try:
        subprocess.run([
            "ocrmypdf", "--force-ocr", "--deskew",
            output_pdf_path, temp_output_pdf
        ], check=True)
        # Replace the original output with the OCR-processed file.
        os.replace(temp_output_pdf, output_pdf_path)
        logger.info("OCRmyPDF processing complete. The output PDF is now searchable.")
    except subprocess.CalledProcessError as ocrmypdf_error:
        logger.error(f"OCRmyPDF failed: {ocrmypdf_error}")
    
except Exception as e:
    logger.error(f"ERROR: {str(e)}")
    logger.error(traceback.format_exc())