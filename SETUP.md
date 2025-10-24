# DPR Quality Assessment System - Setup Guide

## Quick Start with Docker

### Prerequisites
- Docker 20.0+
- Docker Compose 2.0+
- 8GB+ RAM
- 20GB+ free disk space

### 1. Environment Setup

Create environment files:

```bash
# Copy environment templates
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Update the environment variables in the `.env` files:

**Backend (.env)**
```env
# Database Configuration
MONGODB_URL=mongodb://admin:secure_password_123@mongodb:27017
REDIS_URL=redis://redis:6379

# Security
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application
DEBUG=false
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com
```

**Frontend (.env)**
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=DPR Assessment System
```

### 2. Start the Application

```bash
# Build and start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **MongoDB**: localhost:27017
- **Redis**: localhost:6379

### 4. Initial Setup

Create an admin user:

```bash
# Access backend container
docker-compose exec backend bash

# Create admin user (inside container)
python -c "
from app.services.mongodb_service import get_user_service
from app.core.security import get_password_hash
import asyncio

async def create_admin():
    user_service = get_user_service()
    admin_data = {
        'email': 'admin@mdoner.gov.in',
        'username': 'admin',
        'full_name': 'System Administrator',
        'hashed_password': get_password_hash('admin123'),
        'role': 'admin',
        'is_superuser': True,
        'department': 'MDoNER'
    }
    user_id = await user_service.create_user(admin_data)
    print(f'Admin user created with ID: {user_id}')

asyncio.run(create_admin())
"
```

## Manual Setup (Development)

### Backend Setup

1. **Python Environment**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Install System Dependencies**
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin poppler-utils

# macOS
brew install tesseract poppler

# Windows
# Download and install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
```

3. **Download AI Models**
```bash
python -m spacy download en_core_web_sm
```

4. **Database Setup**
- Install MongoDB 7.0+
- Install Redis 7.0+
- Run the initialization script: `mongosh < ../database/mongodb/init-mongo.js`

5. **Start Backend**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. **Node.js Environment**
```bash
cd frontend
npm install
```

2. **Start Development Server**
```bash
npm run dev
```

## Project Structure

```
25185/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core configurations
│   │   ├── models/         # Data models
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utilities
│   ├── Dockerfile
│   ├── requirements.txt
│   └── main.py
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── store/          # Redux store
│   │   └── locales/        # i18n translations
│   ├── Dockerfile
│   └── package.json
├── ai_models/              # AI/ML models
├── database/               # Database configs
├── deployment/             # Docker & deployment
├── docs/                   # Documentation
├── tests/                  # Test suites
└── docker-compose.yml
```

## Key Features

### 1. Multi-language Support
- English (en)
- Hindi (hi)
- Assamese (as)

### 2. Supported File Formats
- PDF documents
- DOC/DOCX files
- Text files
- Maximum size: 50MB

### 3. Project Types Supported
- Road construction
- Healthcare facilities
- Tourism development
- Educational infrastructure
- Agriculture projects
- General infrastructure

### 4. Analysis Features
- **Completeness Score**: Missing sections detection
- **Technical Feasibility**: Engineering and technical validation
- **Compliance Score**: MDoNER guideline compliance
- **Risk Assessment**: Cost, timeline, and environmental risks

## Troubleshooting

### Common Issues

1. **MongoDB Connection Failed**
   ```bash
   # Check MongoDB status
   docker-compose logs mongodb
   
   # Restart MongoDB
   docker-compose restart mongodb
   ```

2. **Backend Not Starting**
   ```bash
   # Check backend logs
   docker-compose logs backend
   
   # Rebuild backend
   docker-compose build backend
   ```

3. **Frontend Build Errors**
   ```bash
   # Clean install
   docker-compose exec frontend rm -rf node_modules package-lock.json
   docker-compose exec frontend npm install
   ```

4. **File Upload Issues**
   - Check file size (max 50MB)
   - Verify file format (PDF, DOC, DOCX)
   - Ensure sufficient disk space

### Performance Optimization

1. **Database Indexing**
   - Indexes are automatically created during initialization
   - Monitor query performance in production

2. **File Storage**
   - Large files are stored in MongoDB GridFS
   - Consider using cloud storage for production

3. **Caching**
   - Redis is used for session management
   - API responses are cached for better performance

## Security Considerations

1. **Authentication**
   - JWT tokens with configurable expiration
   - Password hashing using bcrypt

2. **File Upload Security**
   - File type validation
   - Size limits enforced
   - Malware scanning recommended for production

3. **API Security**
   - Rate limiting implemented
   - CORS configured
   - Input validation on all endpoints

## Production Deployment

### Environment Variables
Update production environment variables:
- Change default passwords
- Use strong secret keys
- Configure proper CORS origins
- Enable SSL/TLS

### Monitoring
- Set up application monitoring
- Configure log aggregation
- Monitor database performance
- Set up alerting for critical issues

### Backup Strategy
- Regular MongoDB backups
- File storage backups
- Configuration backups

## Support

For technical support and questions:
- Email: support@dpr-assessment.gov.in
- Documentation: http://localhost:8000/docs
- Issues: Create issues in the project repository