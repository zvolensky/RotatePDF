import pytest
import tempfile
import os


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_pdf_path(temp_dir):
    """Create a sample PDF file path for testing."""
    pdf_path = os.path.join(temp_dir, "test.pdf")
    # Create a minimal PDF file for testing
    with open(pdf_path, "wb") as f:
        # This is a minimal PDF content (not a real PDF, just for path testing)
        f.write(b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n/Contents 4 0 R\n>>\nendobj\n4 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n72 720 Td\n/F0 12 Tf\n(Hello World) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f\n0000000009 00000 n\n0000000058 00000 n\n0000000115 00000 n\n0000000200 00000 n\ntrailer\n<<\n/Size 5\n/Root 1 0 R\n>>\nstartxref\n284\n%%EOF")
    return pdf_path


@pytest.fixture
def mock_logger():
    """Mock logger for testing."""
    class MockLogger:
        def __init__(self):
            self.messages = []

        def info(self, msg):
            self.messages.append(('INFO', msg))

        def warning(self, msg):
            self.messages.append(('WARNING', msg))

        def error(self, msg):
            self.messages.append(('ERROR', msg))

    return MockLogger()