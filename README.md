# 🤖 AI HR Assistant Chatbot

An intelligent HR assistant powered by CrewAI and Groq LLMs that helps automate recruitment processes including resume analysis, candidate scoring, ranking, and interview question generation.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![CrewAI](https://img.shields.io/badge/CrewAI-0.28.8-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

### 🎯 Core Capabilities
- **Resume Upload**: Batch upload PDFs, DOCX, and TXT files
- **Intelligent Analysis**: AI-powered resume parsing and information extraction
- **Candidate Scoring**: Objective scoring based on customizable criteria
- **Smart Ranking**: Rank candidates with detailed comparative analysis
- **Interview Generation**: Create role-specific technical and behavioral questions
- **Interactive Chat**: Natural conversation interface with context awareness

### 🤖 Multi-Agent Architecture
- **Resume Analyzer Agent**: Extracts and structures resume data
- **Scorer & Ranker Agent**: Evaluates and ranks candidates objectively
- **Interview Generator Agent**: Creates targeted interview questions
- **HR Assistant Orchestrator**: Coordinates all agents and manages workflow

### 💡 Key Benefits
- ✅ 100% Free (uses Groq free tier)
- ✅ Lightweight (no heavy model downloads)
- ✅ Fast processing
- ✅ Beautiful modern UI
- ✅ Easy to deploy locally

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Groq API key (free tier available)

### 1. Get Groq API Key
1. Visit [Groq Console](https://console.groq.com)
2. Sign up for a free account
3. Navigate to **API Keys** section
4. Create a new API key
5. Copy the key

### 2. Installation

```bash
# Clone or download the project
cd hr-assistant-chatbot

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_here
```

### 4. Run the Application

```bash
python app.py
```

Open your browser and navigate to:
```
http://localhost:5000
```

## 📖 Usage Guide

### Step 1: Upload Resumes
- Click the upload zone or drag & drop resume files
- Supports: PDF, DOCX, DOC, TXT formats
- Upload multiple files at once

### Step 2: Set Job Role
- Enter the target job role (e.g., "Senior Software Engineer")
- Optionally add specific job requirements
- Click "Set Job Role"

### Step 3: Analyze Resumes
- Click "Analyze Resumes" button
- AI agents will extract and structure all resume data
- Wait for confirmation message

### Step 4: Score & Rank Candidates
- Click "Score Candidates" to evaluate each candidate
- Click "Rank Candidates" for comparative analysis
- View rankings and detailed insights

### Step 5: Interactive Chat
- Ask questions about candidates
- Request interview questions
- Compare specific candidates
- Get HR recommendations

### Example Queries
```
"Generate interview questions for the top candidate"
"Compare the top 3 candidates"
"What are the key differences between John and Jane?"
"Who has the most experience in Python?"
"Prepare behavioral interview questions for the senior role"
```

## 🏗️ Project Structure

```
hr-assistant-chatbot/
├── app.py                      # Flask application
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (create this)
├── README.md                   # Documentation
│
├── agents/                     # AI Agents
│   ├── __init__.py
│   ├── resume_analyzer.py     # Resume analysis agent
│   ├── scorer_ranker.py       # Scoring & ranking agent
│   ├── interview_generator.py # Interview questions agent
│   └── hr_assistant.py        # Main orchestrator
│
├── utils/                      # Utilities
│   ├── __init__.py
│   ├── resume_parser.py       # Resume text extraction
│   ├── groq_client.py         # Groq API client
│   └── prompts.py             # Prompt templates
│
├── static/                     # Frontend assets
│   ├── css/
│   │   └── style.css          # Styling
│   └── js/
│       └── main.js            # JavaScript logic
│
└── templates/                  # HTML templates
    └── index.html             # Main UI
```

## 🔧 API Endpoints

### Resume Management
- `POST /api/upload` - Upload resume files
- `POST /api/clear` - Clear all resumes

### Job Configuration
- `POST /api/set-job-role` - Set target job role

### Analysis Operations
- `POST /api/analyze` - Analyze all resumes
- `POST /api/score` - Score all candidates
- `POST /api/rank` - Rank all candidates

### Interview & Chat
- `POST /api/interview/<candidate_id>` - Generate interview questions
- `POST /api/chat` - Chat with HR assistant
- `GET /api/summary` - Get current state summary

## ⚙️ Configuration

### Groq Models
Default model: `llama-3.1-70b-versatile`
Fallback model: `llama-3.1-8b-instant`

### Rate Limits (Groq Free Tier)
- 30 requests per minute
- 6,000 tokens per minute
- 14,400 requests per day

### File Upload
- Max file size: 16MB
- Supported formats: PDF, DOCX, DOC, TXT

## 🎨 UI Features

- **Modern Dark Theme**: Easy on the eyes
- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Live stats and progress indicators
- **Smooth Animations**: Polished user experience
- **Drag & Drop**: Easy file uploads
- **Interactive Chat**: Natural conversation flow

## 🛠️ Customization

### Modify Scoring Criteria
Edit `utils/prompts.py` - `CANDIDATE_SCORING` template:
```python
Scoring Criteria (Rate each from 0-10):
1. Technical Skills Match (40% weight)
2. Experience Level (30% weight)
3. Education & Certifications (15% weight)
4. Soft Skills & Cultural Fit (15% weight)
```

### Change AI Model
Edit `.env`:
```env
DEFAULT_MODEL=llama-3.1-70b-versatile
FALLBACK_MODEL=llama-3.1-8b-instant
```

### Customize UI Colors
Edit `static/css/style.css` - `:root` variables:
```css
:root {
    --primary: #6366f1;
    --secondary: #8b5cf6;
    --success: #10b981;
    --danger: #ef4444;
    /* ... more colors */
}
```

## 🐛 Troubleshooting

### Issue: "GROQ_API_KEY not found"
**Solution**: Make sure you've created a `.env` file with your API key

### Issue: Resume parsing fails
**Solution**: Ensure files are valid PDFs/DOCX and not password-protected

### Issue: Slow responses
**Solution**: Check your internet connection and Groq API status

### Issue: Port 5000 already in use
**Solution**: Change port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

## 📊 Performance Tips

1. **Batch Processing**: Upload multiple resumes at once
2. **Clear Cache**: Use "Clear All" button to reset state
3. **Specific Queries**: Ask targeted questions for faster responses
4. **Job Requirements**: Provide detailed requirements for better scoring

## 🔒 Security Notes

- Never commit `.env` file to version control
- Keep API keys secure
- Use HTTPS in production
- Validate all file uploads
- Sanitize user inputs

## 🚢 Deployment

### Local Machine (Development)
Already configured! Just run `python app.py`

### Production (Basic)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

## 📝 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 📧 Support

For issues and questions:
- Check the troubleshooting section
- Review Groq documentation
- Open an issue on GitHub

## 🙏 Credits

Built with:
- [CrewAI](https://github.com/joaomdmoura/crewAI) - Multi-agent framework
- [Groq](https://groq.com) - Fast LLM inference
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [PyPDF2](https://pypdf2.readthedocs.io/) - PDF parsing
- [python-docx](https://python-docx.readthedocs.io/) - DOCX parsing

## ⭐ Features Roadmap

- [ ] Google Drive integration
- [ ] Email notifications
- [ ] Export reports to PDF
- [ ] Candidate database
- [ ] Advanced analytics
- [ ] Multi-language support
- [ ] Voice interview questions

---

**Made with ❤️ for HR professionals**

Happy recruiting! 🎉