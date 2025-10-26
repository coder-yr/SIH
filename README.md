# AI-Powered DPR Quality Assessment and Risk Prediction System for MDoNER

## Problem Statement ID: 25185

### Background
The Ministry of Development of North Eastern Region (MDoNER) funds infrastructure and socio-economic development projects in the North Eastern states. This system automates the evaluation of Detailed Project Reports (DPRs) to streamline approval processes and ensure high-quality project planning.

### Solution Overview
An AI-powered platform that:
- Ingests DPRs in PDF/text formats
- Evaluates completeness, technical feasibility, and compliance
- Detects inconsistencies using NLP and data analytics
- Predicts project risks (cost overruns, delays, environmental impact)
- Provides multi-language support (Assamese, Hindi, English)
- Offers offline functionality for remote areas

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- MongoDB 4.4+
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/sih-25185.git
cd sih-25185
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Environment Configuration
Create `.env` file in backend directory:
```bash
# Database
MONGODB_URL=mongodb://localhost:27017/dpr_assessment

# JWT Secret (generate a secure random string)
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application
DEBUG=True
API_V1_STR=/api/v1

# File Upload
MAX_FILE_SIZE=52428800  # 50MB
ALLOWED_EXTENSIONS=pdf,doc,docx,txt

# CORS (for development)
BACKEND_CORS_ORIGINS=["http://localhost:3000"]
```

### 4. Database Setup
```bash
# Start MongoDB (if not already running)
mongod

# Run the application
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Frontend Setup
```bash
cd frontend
npm install
```

### 6. Start Frontend Development Server
```bash
npm run dev
```

### 7. Access the Application
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs

## 📋 Detailed Installation Guide

### Backend Installation

#### 1. Python Environment
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Database Configuration
Ensure MongoDB is running on `localhost:27017`. The application will automatically create the required collections.

#### 3. Environment Variables
Create a `.env` file in the backend directory with the following variables:

```env
# Database
MONGODB_URL=mongodb://localhost:27017/dpr_assessment

# Security
JWT_SECRET_KEY=your-very-long-secret-key-here-generate-randomly
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Settings
DEBUG=True
API_V1_STR=/api/v1

# File Upload Configuration
MAX_FILE_SIZE=52428800
ALLOWED_EXTENSIONS=pdf,doc,docx,txt

# CORS Settings (add your frontend URL)
BACKEND_CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]
```

#### 4. Start Backend Server
```bash
# Development mode with auto-reload
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Frontend Installation

#### 1. Node.js Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

#### 2. Environment Configuration
Create `.env` file in frontend directory:
```env
# API Configuration
VITE_API_BASE_URL=http://localhost:8000/api/v1

# Application
VITE_APP_TITLE=DPR Assessment System
VITE_APP_VERSION=1.0.0
```

#### 3. Start Development Server
```bash
# Development mode
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Database Setup

#### MongoDB Installation
1. **Windows:**
   - Download from: https://www.mongodb.com/try/download/community
   - Install and start MongoDB service

2. **Linux/Ubuntu:**
   ```bash
   sudo apt update
   sudo apt install mongodb
   sudo systemctl start mongodb
   ```

3. **macOS:**
   ```bash
   brew install mongodb-community
   brew services start mongodb-community
   ```

#### Database Collections
The application automatically creates these MongoDB collections:
- `users` - User authentication data
- `documents` - DPR document metadata
- `dpr_analysis` - Analysis results
- `risk_assessments` - Risk prediction data
- `compliance_checks` - Compliance evaluation data

### AI/ML Model Setup

#### 1. Install ML Dependencies
```bash
# In backend virtual environment
pip install transformers torch spacy scikit-learn nltk
```

#### 2. Download NLP Models
```bash
# Download spaCy model
python -m spacy download en_core_web_sm

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('vader_lexicon')"
```

### AI/ML Model Management

**Important:** Large AI model files are not included in this repository due to GitHub's file size limits. They are moved to `ai_models_backup/` during setup.

#### Restoring AI Models
If you need the AI models for local development:

```bash
# Copy models back (if they exist in backup)
cp -r ai_models_backup/* ai_models/ 2>/dev/null || echo "No backup models found"

# Or download fresh models
cd backend
python -c "
import os
os.makedirs('ai_models/transformers', exist_ok=True)
# Download models as needed by your application
"
```

#### Model Requirements
The application expects these models:
- **HuggingFace Transformers**: facebook/bart-large-mnli for text classification
- **spaCy**: en_core_web_sm for NLP processing
- **Custom Risk Models**: Trained joblib models for risk assessment

**Note:** Models are automatically downloaded when first running the application if not present.

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

### Integration Tests
```bash
# Run all tests
cd backend
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=app --cov-report=html
```

## 🚀 Deployment

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up -d

# Build images
docker-compose build

# View logs
docker-compose logs -f
```

### Manual Deployment
1. **Backend:** Deploy on server with Python 3.8+ and MongoDB
2. **Frontend:** Build static files and serve with Nginx
3. **Database:** Use MongoDB Atlas or self-hosted MongoDB

## 📁 Project Structure

```
25185/
├── backend/                 # FastAPI backend services
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core configurations
│   │   ├── models/         # Data models
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utility functions
│   ├── requirements.txt
│   ├── .env                # Environment variables
│   └── main.py
├── frontend/               # React dashboard
│   ├── public/
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── locales/        # Multi-language support (en, hi, as)
│   │   └── utils/          # Utility functions
│   ├── package.json
│   ├── .env                # Frontend environment
│   └── vite.config.ts
├── ai_models_backup/       # Large AI model files (not in git)
│   ├── transformers/      # HuggingFace models
│   ├── risk_models/       # Custom ML models
│   └── compliance/        # Compliance checking models
├── deployment/            # Deployment configurations
│   └── docker/           # Docker files
├── docs/                  # Documentation
│   ├── api/              # API documentation
│   ├── user_guide/       # User manuals
│   └── technical/        # Technical docs
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## 🔧 Development

### Code Quality
```bash
# Backend linting
cd backend
flake8 app/ --count --select=E9,F63,F7,F82 --show-source --statistics
black app/

# Frontend linting
cd frontend
npm run lint
npm run lint:fix
```

### Database Management
```bash
# Access MongoDB
mongosh
use dpr_assessment
db.documents.find().pretty()
```

### API Testing
```bash
# Test API endpoints
curl http://localhost:8000/api/v1/health

# Test with authentication
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"test123"}'
```

## 🌐 Multi-language Support

The application supports:
- **English (en)** - Default language
- **Hindi (hi)** - Regional language support
- **Assamese (as)** - Regional language support

### Adding Translations
1. Add translation keys to `frontend/src/locales/`
2. Update components to use `useTranslation()` hook
3. Test language switching in Settings

## 📱 Offline Functionality

The frontend is built as a Progressive Web App (PWA):
- Service worker for offline caching
- Offline form submission
- Cached analysis results
- Background sync when online

## 🔒 Security Features

- JWT-based authentication
- Password hashing with bcrypt
- CORS protection
- File upload validation
- SQL injection prevention
- XSS protection

## 📊 Monitoring

### Health Checks
- **Backend:** http://localhost:8000/api/v1/health
- **Frontend:** Check browser console for errors

### Logs
- Backend logs: Check terminal output
- Frontend logs: Browser developer tools (F12)

## 🆘 Troubleshooting

### Common Issues

#### Backend Issues
```bash
# MongoDB connection error
# Solution: Start MongoDB service
sudo systemctl start mongodb

# Port already in use
# Solution: Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Import errors
# Solution: Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

#### Frontend Issues
```bash
# Node modules error
# Solution: Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Build errors
# Solution: Check TypeScript types
npm run lint
```

#### Integration Issues
```bash
# API connection errors
# Solution: Check backend is running and CORS settings
curl http://localhost:8000/api/v1/health

# Authentication errors
# Solution: Check JWT token and login
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 API Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **API Endpoints:** See `docs/api/` directory

## 📄 License

This project is developed for the Smart India Hackathon 2025.

## 👥 Development Team Requirements

- **Backend Developer:** Python, FastAPI, Database design
- **Frontend Developer:** React, JavaScript, UI/UX
- **AI/ML Engineer:** NLP, Machine Learning, Data Science
- **DevOps Engineer:** Docker, Kubernetes, Cloud deployment
- **Domain Expert:** Government processes, DPR standards

## 📞 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the documentation in `docs/` directory
3. Check existing issues on GitHub
4. Create a new issue with detailed information

---

**🎯 Happy Analyzing! 🎯**

*Built with ❤️ for Smart India Hackathon 2025*
