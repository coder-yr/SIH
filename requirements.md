# Project Requirements and Dependencies

## Backend Requirements (Python 3.9+)

### Core Framework
- fastapi==0.104.1
- uvicorn[standard]==0.24.0
- pydantic==2.5.0
- python-multipart==0.0.6

### Database
- sqlalchemy==2.0.23
- psycopg2-binary==2.9.9
- pymongo==4.6.0
- redis==5.0.1
- alembic==1.13.0

### AI/ML Libraries
- transformers==4.36.0
- torch==2.1.1
- spacy==3.7.2
- scikit-learn==1.3.2
- nltk==3.8.1
- numpy==1.24.4
- pandas==2.1.4

### PDF Processing
- PyPDF2==3.0.1
- pdfplumber==0.10.0
- pytesseract==0.3.10
- Pillow==10.1.0

### Authentication & Security
- python-jose[cryptography]==3.3.0
- passlib[bcrypt]==1.7.4
- python-dotenv==1.0.0

### Task Queue
- celery==5.3.4
- kombu==5.3.4

### Testing
- pytest==7.4.3
- pytest-asyncio==0.21.1
- httpx==0.25.2

## Frontend Requirements (Node.js 18+)

### Core Framework
- react==18.2.0
- react-dom==18.2.0
- typescript==5.3.3

### UI Components
- @mui/material==5.14.20
- @mui/icons-material==5.14.19
- @emotion/react==11.11.1
- @emotion/styled==11.11.0

### Routing & State Management
- react-router-dom==6.20.1
- @reduxjs/toolkit==1.9.7
- react-redux==8.1.3

### Internationalization
- react-i18next==13.5.0
- i18next==23.7.6

### Data Visualization
- chart.js==4.4.0
- react-chartjs-2==5.2.0

### HTTP Client
- axios==1.6.2

### PWA Support
- workbox-webpack-plugin==7.0.0

### Development Tools
- vite==5.0.0
- @vitejs/plugin-react==4.2.0
- eslint==8.55.0
- prettier==3.1.0

## Development Environment

### Required Software
- Python 3.9+
- Node.js 18+
- PostgreSQL 14+
- MongoDB 7+
- Redis 7+
- Docker 24+

### Language Models
- Download spaCy English model: `python -m spacy download en_core_web_sm`
- Hugging Face transformers models for multilingual support

### System Requirements
- Minimum 8GB RAM
- 50GB free disk space
- GPU recommended for AI model training

## Installation Commands

### Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Database Setup
```bash
# PostgreSQL
createdb dpr_assessment

# MongoDB
mongosh
use dpr_documents
```

## Environment Variables

Create `.env` files in backend and frontend directories with:

### Backend (.env)
```
DATABASE_URL=postgresql://user:password@localhost/dpr_assessment
MONGODB_URL=mongodb://localhost:27017/dpr_documents
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Frontend (.env)
```
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=DPR Assessment System
```