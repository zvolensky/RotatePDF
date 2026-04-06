from flask import Flask, request, jsonify
import subprocess
import os

app = Flask(__name__)

@app.route('/run-rotatepdf', methods=['POST'])
def run_rotatepdf():
    data = request.json
    pdf_path = data.get('pdf_path')

    if not pdf_path:
        return jsonify({'error': 'No PDF path provided'}), 400

    try:
        exe_path = r"C:\Users\Thoma\Documents\scan_to_Evernote\RotatePDF.exe"

        # Ensure the PDF file exists before executing
        if not os.path.exists(pdf_path):
            return jsonify({'error': f'File not found: {pdf_path}'}), 404

        # Run the .exe file with the PDF file as an argument
        subprocess.run([exe_path, pdf_path], check=True)

        return jsonify({'status': 'success', 'message': f'Processed {pdf_path}'})
    except subprocess.CalledProcessError as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)