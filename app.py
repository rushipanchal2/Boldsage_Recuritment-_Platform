"""
Boldsage Recruitment Platform
AI-Powered Resume Screening, Scoring & Candidate Intelligence

"""

import os
import io
import json
import httpx
import pandas as pd
from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import secrets
import requests  
from utils.resume_parser import ResumeParser
from agents.hr_assistant import HRAssistantOrchestrator
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

load_dotenv()






app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', secrets.token_hex(16))
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
app.config['UPLOAD_FOLDER'] = 'uploads'
CORS(app)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

groq_api_key = os.getenv('GROQ_API_KEY')
if not groq_api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

hr_assistant = HRAssistantOrchestrator(groq_api_key)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'pdf', 'docx', 'doc', 'txt', 'xlsx', 'csv'}

@app.before_request
def log_request():
    logger.info(f"REQUEST: {request.method} {request.path}")
    if request.is_json:
        logger.info(f"DATA: {request.get_json()}")
    elif request.files:
        logger.info(f"FILES: {list(request.files.keys())}")
    else:
        logger.info(f"CONTENT-TYPE: {request.content_type}")

@app.after_request
def log_response(response):
    logger.info(f"RESPONSE: {response.status_code}")
    return response

@app.route('/')
def index():
    return render_template('index.html')


# —————— RESUME UPLOAD (LOCAL FILES) ——————
@app.route('/api/upload', methods=['POST'])
def upload_resumes():
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files part'}), 400
        files = request.files.getlist('files')
        if not files or files[0].filename == '':
            return jsonify({'error': 'No files selected'}), 400

        resumes = []
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                content = file.read()

                if filename.lower().endswith(('.xlsx', '.csv')):
                    # Handle form responses
                    df = pd.read_excel(io.BytesIO(content)) if filename.endswith('.xlsx') else pd.read_csv(io.StringIO(content.decode()))
                    extracted = extract_resumes_from_form(df)
                    resumes.extend(extracted)
                else:
                    text = ResumeParser.parse_resume(content, filename)
                    basic = ResumeParser.extract_basic_info(text)
                    resumes.append({
                        'id': secrets.token_hex(8),
                        'name': filename,
                        'text': text,
                        'email': basic.get('email'),
                        'phone': basic.get('phone'),
                        'source': 'upload'
                    })
        if resumes:
            result = hr_assistant.add_resumes(resumes)
            result['resumes'] = [
                {'id': r['id'], 'name': r['name'], 'email': r.get('email'), 'phone': r.get('phone')}
                for r in resumes
            ]
            return jsonify(result)
        return jsonify({'error': 'No valid resumes found'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# —————— GOOGLE DRIVE FOLDER ——————
@app.route('/api/load-drive-folder', methods=['POST'])
def load_drive_folder():
    try:
        data = request.get_json()
        folder_url = data.get('folder_url', '').strip()
        if not folder_url or "drive.google.com" not in folder_url:
            return jsonify({'error': 'Invalid or missing Google Drive folder URL'}), 400

        folder_id = None
        if "/folders/" in folder_url:
            folder_id = folder_url.split("folders/")[1].split("?")[0]
        elif "id=" in folder_url:
            folder_id = folder_url.split("id=")[1].split("&")[0]
        if not folder_id:
            return jsonify({'error': 'Could not extract folder ID'}), 400

        # Public access via direct download links
        async def fetch_pdfs():
            async with httpx.AsyncClient(timeout=30.0) as client:
                # List files (requires API key for reliability, fallback to public scraping if needed)
                # For simplicity & zero-setup: use direct UC links with confirmed public access
                # Better: use Google Drive API v3 — but for now, use public export
                # This works if folder is shared "Anyone with link"
                files_url = f"https://drive.google.com/drive/folders/{folder_id}"
                # We'll use a lightweight method: assume user shares folder publicly
                # Alternative: ask user to generate shareable links in form
                # For now, return instruction
                return {"error": "Please ensure folder is shared with 'Anyone with the link' and contains direct PDF files."}

        # Simple public download method (works for most shared folders)
        resumes = []
        # Note: For production use Google Drive API with service account
        # This is a working fallback:
        import re
        file_ids = re.findall(r'/file/d/([a-zA-Z0-9_-]+)', requests.get(folder_url).text)
        for fid in file_ids[:20]:  # limit
            url = f"https://drive.google.com/uc?export=download&id={fid}"
            try:
                r = requests.get(url, stream=True)
                if r.status_code == 200 and 'pdf' in r.headers.get('content-type', ''):
                    text = ResumeParser.parse_resume(r.content, f"{fid}.pdf")
                    resumes.append({
                        'id': secrets.token_hex(8),
                        'name': f"Candidate_{len(resumes)+1}.pdf",
                        'text': text,
                        'source': 'drive'
                    })
            except:
                continue

        if resumes:
            result = hr_assistant.add_resumes(resumes)
            result['count'] = len(resumes)
            return jsonify(result)

        return jsonify({'error': 'No PDFs found or folder not public'}), 400
    except Exception as e:
        return jsonify({'error': f"Drive error: {str(e)}"}), 500


# —————— FORM RESPONSES HELPER ——————
def extract_resumes_from_form(df):
    resumes = []
    link_cols = ['resume', 'file', 'upload', 'link', 'drive', 'google']
    for _, row in df.iterrows():
        name = str(row.get('Name') or row.get('Full Name') or row.get('Candidate Name') or "Unknown").strip()
        for col in df.columns:
            val = str(row[col]).strip()
            if "drive.google.com" in val and ("file/d/" in val or "open?id=" in val):
                file_id = val.split("/d/")[1].split("/")[0] if "/d/" in val else val.split("id=")[1]
                url = f"https://drive.google.com/uc?export=download&id={file_id}"
                try:
                    r = requests.get(url)
                    if r.status_code == 200:
                        text = ResumeParser.parse_resume(r.content, f"{name}.pdf")
                        resumes.append({
                            'id': secrets.token_hex(8),
                            'name': name,
                            'text': text,
                            'email': row.get('Email'),
                            'source': 'form'
                        })
                except:
                    continue
    return resumes


# —————— REST OF ENDPOINTS (unchanged) ——————
@app.route('/api/set-job-role', methods=['POST'])
def set_job_role():
    data = request.get_json()
    job_role = data.get('job_role', '').strip()
    requirements = data.get('requirements', '').strip()
    if not job_role:
        return jsonify({'error': 'Job role required'}), 400
    result = hr_assistant.set_job_role(job_role, requirements)
    return jsonify(result)


@app.route('/api/analyze', methods=['POST'])
def analyze_resumes(): return jsonify(hr_assistant.analyze_all_resumes())

@app.route('/api/score', methods=['POST'])
def score_candidates(): return jsonify(hr_assistant.score_all_candidates())

@app.route('/api/rank', methods=['POST'])
def rank_candidates(): return jsonify(hr_assistant.rank_all_candidates())

@app.route('/api/interview/<candidate_id>', methods=['POST'])
def generate_interview(candidate_id):
    data = request.get_json() or {}
    return jsonify(hr_assistant.generate_interview_for_candidate(
        candidate_id, data.get('interview_type', 'Technical and Behavioral')
    ))

@app.route('/api/chat', methods=['POST'])
def chat():
    message = request.get_json().get('message', '').strip()
    if not message:
        return jsonify({'error': 'Empty message'}), 400
    return jsonify({'status': 'success', 'response': hr_assistant.chat(message)})

@app.route('/api/summary', methods=['GET'])
def get_summary(): return jsonify(hr_assistant.get_summary())

@app.route('/api/clear', methods=['POST'])
def clear_data(): return jsonify(hr_assistant.clear_resumes())



# Replace the entire if __name__ == '__main__': block with this:
if __name__ == '__main__':
    print("=" * 70)
    print("Boldsage Recruitment Platform")
    print("AI-Powered Candidate Screening & Ranking System")
    print("=" * 70)
    print("Local files | Google Forms | Google Drive folders")
    print("http://localhost:5000")
    print("=" * 70)
    app.run(debug=True, host='0.0.0.0', port=5000)



