import os
import json
from flask import Flask, render_template, request, jsonify
from doctr.models import ocr_predictor
from doctr.io import DocumentFile
import torch

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
JSON_FILE = 'database.json'

# Ensure the upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize DocTR
# It will use GPU if available, otherwise CPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = ocr_predictor(pretrained=True).to(device)

def append_to_json(new_data):
    """Safely loads, appends, and saves data to the local JSON file."""
    data = []
    
    # 1. Check if file exists and isn't empty to avoid JSONDecodeError
    if os.path.exists(JSON_FILE) and os.path.getsize(JSON_FILE) > 0:
        try:
            with open(JSON_FILE, 'r') as f:
                data = json.load(f)
        except json.JSONDecodeError:
            # If file is corrupted or invalid, we start with an empty list
            data = []
    
    # 2. Append the new OCR entry
    data.append(new_data)
    
    # 3. Write back to the file
    with open(JSON_FILE, 'w') as f:
        json.dump(data, f, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({"error": "No file selected"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No filename provided"}), 400

    # Save file locally
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    try:
        # Run local OCR
        doc = DocumentFile.from_images(filepath)
        result = model(doc)
        
        # Extract plain text for the UI
        # We join blocks/lines into a single readable string
        extracted_text = ""
        export_data = result.export()
        
        for page in export_data['pages']:
            for block in page['blocks']:
                for line in block['lines']:
                    for word in line['words']:
                        extracted_text += word['value'] + " "
                    extracted_text += "\n"

        # Prepare the entry for our JSON database
        entry = {
            "filename": file.filename,
            "extracted_text": extracted_text.strip(),
            "full_details": export_data 
        }
        
        # Save to local JSON
        append_to_json(entry)
        
        return jsonify({
            "status": "success",
            "text": entry["extracted_text"]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Localhost only for privacy
    app.run(host='127.0.0.1', port=5000, debug=True)