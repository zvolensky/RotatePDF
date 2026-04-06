import pytest
import json
from unittest.mock import Mock, patch
from run_rotatepdf_api import app


class TestRotatePDFAPI:
    """Test cases for the RotatePDF REST API."""

    @pytest.fixture
    def client(self):
        """Create a test client for the Flask app."""
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client

    def test_run_rotatepdf_success(self, client):
        """Test successful PDF processing via API."""
        test_pdf_path = "/path/to/test.pdf"

        with patch('os.path.exists', return_value=True), \
             patch('subprocess.run') as mock_subprocess:

            mock_subprocess.return_value = Mock()

            response = client.post('/run-rotatepdf',
                                 data=json.dumps({'pdf_path': test_pdf_path}),
                                 content_type='application/json')

            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['status'] == 'success'
            assert test_pdf_path in data['message']

    def test_run_rotatepdf_missing_pdf_path(self, client):
        """Test API call without pdf_path."""
        response = client.post('/run-rotatepdf',
                             data=json.dumps({}),
                             content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'No PDF path provided' in data['error']

    def test_run_rotatepdf_file_not_found(self, client):
        """Test API call with non-existent file."""
        test_pdf_path = "/path/to/nonexistent.pdf"

        with patch('os.path.exists', return_value=False):
            response = client.post('/run-rotatepdf',
                                 data=json.dumps({'pdf_path': test_pdf_path}),
                                 content_type='application/json')

            assert response.status_code == 404
            data = json.loads(response.data)
            assert 'error' in data
            assert 'File not found' in data['error']

    def test_run_rotatepdf_subprocess_error(self, client):
        """Test API call when subprocess fails."""
        test_pdf_path = "/path/to/test.pdf"

        with patch('os.path.exists', return_value=True), \
             patch('subprocess.run') as mock_subprocess:

            from subprocess import CalledProcessError
            mock_subprocess.side_effect = CalledProcessError(1, 'RotatePDF.exe', 'Processing failed')

            response = client.post('/run-rotatepdf',
                                 data=json.dumps({'pdf_path': test_pdf_path}),
                                 content_type='application/json')

            assert response.status_code == 500
            data = json.loads(response.data)
            assert data['status'] == 'error'
            assert 'Processing failed' in str(data['message'])

    def test_run_rotatepdf_invalid_json(self, client):
        """Test API call with invalid JSON."""
        response = client.post('/run-rotatepdf',
                             data='invalid json',
                             content_type='application/json')

        # Flask should handle JSON parsing errors
        assert response.status_code in [400, 500]

    @patch('subprocess.run')
    def test_exe_path_configuration(self, mock_subprocess, client):
        """Test that the correct executable path is used."""
        test_pdf_path = "/path/to/test.pdf"
        expected_exe_path = r"C:\Users\Thoma\Documents\scan_to_Evernote\RotatePDF.exe"

        with patch('os.path.exists', return_value=True):
            client.post('/run-rotatepdf',
                       data=json.dumps({'pdf_path': test_pdf_path}),
                       content_type='application/json')

            # Verify subprocess.run was called with correct exe path
            mock_subprocess.assert_called_once()
            args, kwargs = mock_subprocess.call_args
            assert args[0][0] == expected_exe_path
            assert args[0][1] == test_pdf_path</content>
<parameter name="filePath">c:\Users\Thoma\Documents\Python Scripts\RotatePDF\tests\test_api.py