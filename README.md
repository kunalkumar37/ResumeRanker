# ATS-Score

A free web app that accepts a Job Description and a Resume, computes an explainable ATS match score (0–100), estimates selection probability, highlights matches/misses, and suggests precise resume edits.

## 🚀 Features

- **Privacy-first**: No storage of user content by default
- **Multiple file formats**: Supports PDF, DOCX, and plain text
- **Explainable scoring**: Combines keyword and semantic matching
- **Actionable recommendations**: Specific resume improvement suggestions
- **Free to use**: No registration required
- **PDF reports**: Download detailed analysis reports

## 🏗️ Architecture

- **Frontend**: React (Next.js) + Tailwind CSS
- **Backend**: FastAPI (Python) with NLP processing
- **Models**: Open-source only (spaCy, SentenceTransformers, scikit-learn)
- **Deployment**: Render (backend) + Vercel (frontend)

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn

### Backend Setup
```bash
cd backend
python start.py
```

Or manually:
```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

Or on Windows:
```bash
cd frontend
start.bat
```

### Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📁 Project Structure

```
ats-score/
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── api/                 # API endpoints
│   │   ├── services/            # Core business logic
│   │   └── data/                # Skills taxonomy
│   ├── tests/                   # Test suite
│   ├── requirements.txt         # Python dependencies
│   ├── Dockerfile              # Container configuration
│   └── start.py               # Startup script
├── frontend/
│   ├── pages/                  # Next.js pages
│   ├── components/             # React components
│   ├── styles/                 # CSS styles
│   ├── package.json           # Node.js dependencies
│   └── start.bat              # Windows startup script
├── docs/                      # Documentation
└── infra/                     # Deployment configs
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
python run_tests.py
```

### Manual Testing
1. Upload a job description (PDF/DOCX/text)
2. Upload a resume (PDF/DOCX/text)
3. Click "Analyze Resume Match"
4. Review the ATS score and recommendations
5. Download the PDF report

## 🚀 Deployment

### Backend (Render)
1. Push code to GitHub
2. Connect repository to Render
3. Configure environment variables
4. Deploy

### Frontend (Vercel)
1. Connect GitHub repository
2. Set `NEXT_PUBLIC_API_BASE_URL` environment variable
3. Deploy

See [docs/DEPLOY.md](docs/DEPLOY.md) for detailed instructions.

## 🔧 Configuration

### Environment Variables

**Backend:**
- `MODEL_CACHE_DIR`: Model cache directory (default: `/tmp/models`)
- `MAX_UPLOAD_SIZE_MB`: Max file size (default: `10`)
- `KEEP_FILES`: Keep uploaded files (default: `false`)

**Frontend:**
- `NEXT_PUBLIC_API_BASE_URL`: Backend API URL

## 📊 API Endpoints

- `POST /api/v1/analyze` - Main analysis endpoint
- `POST /api/v1/parse-only` - Parse documents only
- `POST /api/v1/improve-bullets` - Generate bullet suggestions
- `POST /api/v1/feedback` - Submit user feedback
- `GET /api/v1/health` - Health check

See [docs/API_SPEC.md](docs/API_SPEC.md) for detailed API documentation.

## 🔒 Privacy & Security

- **Default behavior**: No storage of user content
- **Opt-in storage**: Only anonymized data with explicit consent
- **Data retention**: 1 year maximum for opt-in data
- **HTTPS**: All communications encrypted
- **Rate limiting**: 30 requests/minute per IP

## ⚠️ Disclaimer

ATS-Score estimates matching probability using text-similarity heuristics and open-source models. It is not affiliated with any employer. Results are probabilistic and may be influenced by formatting and content.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the documentation
2. Run the test suite
3. Check the API health endpoint
4. Review the logs for errors

## 🎯 Roadmap

- [ ] User accounts and saved reports
- [ ] Multi-language support
- [ ] Advanced LLM-powered suggestions
- [ ] Company-specific ATS profiles
- [ ] Learning-to-rank model training
