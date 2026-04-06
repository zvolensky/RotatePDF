# RotatePDF

A Python script that processes scanned PDF files using OCR (Optical Character Recognition) to automatically detect and correct page orientation, then adds a searchable text layer to make the PDF searchable.

## Features

- **Automatic Orientation Detection**: Uses Tesseract OCR to analyze each page and determine if rotation is needed
- **Page Rotation**: Rotates pages to portrait orientation as needed
- **OCR Text Layer**: Adds a hidden searchable text layer using OCRmyPDF
- **Logging**: Comprehensive logging of the processing steps
- **API Interface**: REST API for remote execution
- **Executable Build**: Can be built into a standalone executable using PyInstaller

## Requirements

### Python Packages
- `pdf2image`
- `pytesseract`
- `PyPDF2`
- `ocrmypdf`
- `flask` (for API server)

### External Tools
- **Poppler**: PDF rendering library (for pdf2image)
- **Tesseract OCR**: OCR engine
- **OCRmyPDF**: PDF OCR processing tool
- **Ghostscript**: PostScript interpreter (required by OCRmyPDF)

## Installation

1. **Clone or download** the repository

2. **Install Python dependencies**:
   ```bash
   pip install pdf2image pytesseract PyPDF2 ocrmypdf flask
   ```

3. **Install external tools**:

   - **Tesseract OCR**: Download and install from [https://github.com/UB-Mannheim/tesseract/wiki](https://github.com/UB-Mannheim/tesseract/wiki)
   - **Poppler**: Download from [https://blog.alivate.com.au/poppler-windows/](https://blog.alivate.com.au/poppler-windows/)
   - **OCRmyPDF**: Install via pip (included above) or system package manager
   - **Ghostscript**: Download from [https://www.ghostscript.com/download/gsdnld.html](https://www.ghostscript.com/download/gsdnld.html)

4. **Configure paths** in `RotatePDF.py`:
   - Update `poppler_path` to point to your Poppler bin directory
   - Update `pytesseract.pytesseract.tesseract_cmd` to point to your Tesseract executable

## Usage

### Command Line

```bash
python RotatePDF.py "path/to/input.pdf"
```

### Batch File (Windows)

```bash
RunRotatePDF.bat "path/to/input.pdf"
```

### PowerShell Script (Windows)

```powershell
.\RunRotatePDF.ps1 "path/to/input.pdf"
```

### API Server

Start the API server:

```bash
python run_rotatepdf_api.py
```

Send a POST request to `http://localhost:5001/run-rotatepdf` with JSON payload:

```json
{
  "pdf_path": "path/to/input.pdf"
}
```

## Output

- **Processed PDF**: Saved to `C:\Users\Thoma\Documents\Add to Evernote\` with the same filename
- **Log file**: Created in `C:\Users\Thoma\Documents\Scan To Evernote\` with `.log` extension
- The output PDF will have corrected orientation and be searchable via OCR text layer

## Building Standalone Executable

Use PyInstaller to create a standalone executable:

```bash
pyinstaller RotatePDF.spec
```

Or create a new spec:

```bash
pyinstaller --onefile RotatePDF.py
```

The executable will be created in the `dist/` directory.

## Configuration

The script uses hardcoded paths for input/output directories. Modify these in the script:

- `output_folder`: Where processed PDFs are saved
- `log_folder`: Where log files are created
- `poppler_path`: Path to Poppler binaries
- `pytesseract.pytesseract.tesseract_cmd`: Path to Tesseract executable

## Troubleshooting

- Ensure all external tools are properly installed and paths are correct
- Check log files for detailed error messages
- Verify input PDF is not corrupted
- Make sure output directories exist and are writable

## Testing

The project includes comprehensive unit tests for all components.

### Running Tests

1. **Install test dependencies**:
   ```bash
   pip install -r requirements-test.txt
   ```

2. **Run tests using the test runner**:
   ```bash
   python run_tests.py
   ```

3. **Or run tests directly with pytest**:
   ```bash
   pytest
   ```

### Test Coverage

The test suite covers:
- Input validation and path generation
- OCR rotation angle detection
- PDF processing and page rotation
- OCR layer addition with OCRmyPDF
- REST API endpoints
- Error handling and edge cases

### Test Structure

```
tests/
├── conftest.py              # Shared test fixtures
├── test_rotatepdf.py        # Tests for main script logic
├── test_api.py              # Tests for REST API
└── test_rotatepdf_module.py # Tests for refactored module functions
```

### Code Coverage

Tests aim for >80% code coverage. Run with coverage report:

```bash
pytest --cov=rotatepdf_module --cov-report=html
```

Then open `htmlcov/index.html` in your browser to view the coverage report.</content>
<parameter name="filePath">c:\Users\Thoma\Documents\Python Scripts\RotatePDF\README.md