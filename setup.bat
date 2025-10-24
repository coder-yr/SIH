@echo off
REM DPR Assessment System - Windows Development Setup Script
REM This script sets up the development environment for the project on Windows

echo 🚀 Setting up DPR Assessment System Development Environment
echo ============================================================

REM Check prerequisites
echo 📋 Checking prerequisites...

where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Docker is required but not installed
    exit /b 1
)

where docker-compose >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is required but not installed
    exit /b 1
)

where node >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Node.js is required but not installed
    exit /b 1
)

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Python 3 is required but not installed
    exit /b 1
)

echo ✅ All prerequisites are installed

REM Create environment files
echo 🔧 Setting up environment files...

if not exist "backend\.env" (
    (
    echo # Database Configuration
    echo MONGODB_URL=mongodb://admin:secure_password_123@localhost:27017
    echo REDIS_URL=redis://localhost:6379
    echo MONGODB_DB=dpr_documents
    echo.
    echo # Security
    echo SECRET_KEY=your-super-secret-key-change-in-production-windows
    echo ALGORITHM=HS256
    echo ACCESS_TOKEN_EXPIRE_MINUTES=30
    echo.
    echo # Application Settings
    echo DEBUG=true
    echo HOST=0.0.0.0
    echo PORT=8000
    echo ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
    echo.
    echo # File Upload
    echo MAX_FILE_SIZE=52428800
    echo UPLOAD_FOLDER=uploads
    echo.
    echo # AI Models
    echo MODEL_CACHE_DIR=ai_models/cache
    echo HUGGINGFACE_CACHE_DIR=ai_models/transformers
    ) > backend\.env
    echo ✅ Created backend\.env
) else (
    echo ⚠️  backend\.env already exists, skipping
)

if not exist "frontend\.env" (
    (
    echo VITE_API_BASE_URL=http://localhost:8000
    echo VITE_APP_NAME=DPR Assessment System
    ) > frontend\.env
    echo ✅ Created frontend\.env
) else (
    echo ⚠️  frontend\.env already exists, skipping
)

REM Setup backend
echo 🐍 Setting up Python backend...
cd backend

if not exist "venv" (
    python -m venv venv
    echo ✅ Created Python virtual environment
)

REM Activate virtual environment and install dependencies
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Download spaCy models
python -m spacy download en_core_web_sm

echo ✅ Backend setup completed
cd ..

REM Setup frontend
echo ⚛️  Setting up React frontend...
cd frontend
npm install
echo ✅ Frontend setup completed
cd ..

REM Setup AI models directory
echo 🤖 Setting up AI models...
mkdir ai_models\cache 2>nul
mkdir ai_models\transformers 2>nul
mkdir ai_models\nlp\models 2>nul
mkdir ai_models\risk_prediction\models 2>nul
mkdir ai_models\compliance\models 2>nul
mkdir ai_models\training\data 2>nul

echo """NLP models for DPR text analysis""" > ai_models\nlp\__init__.py
echo """Risk prediction models for DPR assessment""" > ai_models\risk_prediction\__init__.py
echo """Compliance checking models""" > ai_models\compliance\__init__.py

echo ✅ AI models directory structure created

REM Start databases
echo 🗄️  Starting databases...
docker-compose up -d mongodb redis

echo ⏳ Waiting for MongoDB to be ready...
timeout /t 10 /nobreak >nul
echo ✅ Databases are starting

REM Initialize database
echo 📊 Initializing database...
timeout /t 5 /nobreak >nul
docker-compose exec -T mongodb mongo dpr_documents /docker-entrypoint-initdb.d/init-mongo.js

echo ✅ Database initialized

REM Display completion message
echo.
echo 🎉 Setup completed successfully!
echo ================================
echo.
echo 📍 Next steps:
echo 1. Start the application:
echo    docker-compose up -d
echo.
echo 2. Or start individual services:
echo    Backend:  cd backend ^&^& venv\Scripts\activate ^&^& uvicorn app.main:app --reload
echo    Frontend: cd frontend ^&^& npm run dev
echo.
echo 🌐 Access URLs:
echo    Frontend:    http://localhost:3000
echo    Backend API: http://localhost:8000
echo    API Docs:    http://localhost:8000/docs
echo.
echo 👤 Sample Login Credentials:
echo    Admin:    admin@mdoner.gov.in / admin123
echo    Analyst:  analyst@mdoner.gov.in / analyst123
echo.
echo 📚 Documentation:
echo    Setup Guide: .\SETUP.md
echo    API Docs:    .\docs\API.md
echo.

pause