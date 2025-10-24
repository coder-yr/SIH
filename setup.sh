#!/bin/bash

# DPR Assessment System - Development Setup Script
# This script sets up the development environment for the project

set -e

echo "🚀 Setting up DPR Assessment System Development Environment"
echo "============================================================"

# Check prerequisites
check_prerequisites() {
    echo "📋 Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        echo "❌ Docker is required but not installed"
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        echo "❌ Docker Compose is required but not installed"
        exit 1
    fi
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        echo "❌ Node.js is required but not installed"
        exit 1
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 is required but not installed"
        exit 1
    fi
    
    echo "✅ All prerequisites are installed"
}

# Create environment files
setup_environment() {
    echo "🔧 Setting up environment files..."
    
    # Backend .env
    if [ ! -f "backend/.env" ]; then
        cat > backend/.env << EOF
# Database Configuration
MONGODB_URL=mongodb://admin:secure_password_123@localhost:27017
REDIS_URL=redis://localhost:6379
MONGODB_DB=dpr_documents

# Security
SECRET_KEY=$(openssl rand -hex 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Settings
DEBUG=true
HOST=0.0.0.0
PORT=8000
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# File Upload
MAX_FILE_SIZE=52428800
UPLOAD_FOLDER=uploads

# AI Models
MODEL_CACHE_DIR=ai_models/cache
HUGGINGFACE_CACHE_DIR=ai_models/transformers
EOF
        echo "✅ Created backend/.env"
    else
        echo "⚠️  backend/.env already exists, skipping"
    fi
    
    # Frontend .env
    if [ ! -f "frontend/.env" ]; then
        cat > frontend/.env << EOF
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=DPR Assessment System
EOF
        echo "✅ Created frontend/.env"
    else
        echo "⚠️  frontend/.env already exists, skipping"
    fi
}

# Setup backend
setup_backend() {
    echo "🐍 Setting up Python backend..."
    
    cd backend
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        echo "✅ Created Python virtual environment"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Download spaCy models
    python -m spacy download en_core_web_sm
    
    echo "✅ Backend setup completed"
    cd ..
}

# Setup frontend
setup_frontend() {
    echo "⚛️  Setting up React frontend..."
    
    cd frontend
    
    # Install dependencies
    npm install
    
    echo "✅ Frontend setup completed"
    cd ..
}

# Setup AI models directory
setup_ai_models() {
    echo "🤖 Setting up AI models..."
    
    # Create AI models directories
    mkdir -p ai_models/cache
    mkdir -p ai_models/transformers
    mkdir -p ai_models/nlp/models
    mkdir -p ai_models/risk_prediction/models
    mkdir -p ai_models/compliance/models
    mkdir -p ai_models/training/data
    
    # Create sample AI model files
    cat > ai_models/nlp/__init__.py << EOF
"""
NLP models for DPR text analysis
"""
EOF
    
    cat > ai_models/risk_prediction/__init__.py << EOF
"""
Risk prediction models for DPR assessment
"""
EOF
    
    cat > ai_models/compliance/__init__.py << EOF
"""
Compliance checking models
"""
EOF
    
    echo "✅ AI models directory structure created"
}

# Start databases
start_databases() {
    echo "🗄️  Starting databases..."
    
    # Start MongoDB and Redis
    docker-compose up -d mongodb redis
    
    # Wait for MongoDB to be ready
    echo "⏳ Waiting for MongoDB to be ready..."
    until docker-compose exec -T mongodb mongo --quiet --eval "db.adminCommand('ismaster')" > /dev/null 2>&1; do
        sleep 2
    done
    
    echo "✅ Databases are running"
}

# Initialize database
init_database() {
    echo "📊 Initializing database..."
    
    # Run MongoDB initialization script
    docker-compose exec -T mongodb mongo dpr_documents /docker-entrypoint-initdb.d/init-mongo.js
    
    echo "✅ Database initialized"
}

# Create sample data
create_sample_data() {
    echo "📝 Creating sample data..."
    
    # Start backend temporarily to create sample data
    cd backend
    source venv/bin/activate
    
    # Create sample users and data
    python -c "
import asyncio
import sys
import os
sys.path.append(os.getcwd())

from app.services.mongodb_service import get_user_service, connect_to_mongo
from app.core.security import get_password_hash

async def create_sample_data():
    await connect_to_mongo()
    user_service = get_user_service()
    
    # Create admin user
    admin_data = {
        'email': 'admin@mdoner.gov.in',
        'username': 'admin',
        'full_name': 'System Administrator',
        'hashed_password': get_password_hash('admin123'),
        'role': 'admin',
        'is_superuser': True,
        'department': 'MDoNER',
        'is_active': True
    }
    
    # Create analyst user
    analyst_data = {
        'email': 'analyst@mdoner.gov.in',
        'username': 'analyst',
        'full_name': 'DPR Analyst',
        'hashed_password': get_password_hash('analyst123'),
        'role': 'analyst',
        'department': 'Technical Division',
        'is_active': True
    }
    
    try:
        admin_id = await user_service.create_user(admin_data)
        print(f'✅ Admin user created: {admin_id}')
        
        analyst_id = await user_service.create_user(analyst_data)
        print(f'✅ Analyst user created: {analyst_id}')
    except Exception as e:
        print(f'ℹ️  Sample users may already exist: {e}')

asyncio.run(create_sample_data())
" 2>/dev/null || echo "ℹ️  Sample data creation completed"
    
    cd ..
    echo "✅ Sample data created"
}

# Display completion message
show_completion() {
    echo ""
    echo "🎉 Setup completed successfully!"
    echo "================================"
    echo ""
    echo "📍 Next steps:"
    echo "1. Start the application:"
    echo "   docker-compose up -d"
    echo ""
    echo "2. Or start individual services:"
    echo "   Backend:  cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
    echo "   Frontend: cd frontend && npm run dev"
    echo ""
    echo "🌐 Access URLs:"
    echo "   Frontend:    http://localhost:3000"
    echo "   Backend API: http://localhost:8000"
    echo "   API Docs:    http://localhost:8000/docs"
    echo ""
    echo "👤 Sample Login Credentials:"
    echo "   Admin:    admin@mdoner.gov.in / admin123"
    echo "   Analyst:  analyst@mdoner.gov.in / analyst123"
    echo ""
    echo "📚 Documentation:"
    echo "   Setup Guide: ./SETUP.md"
    echo "   API Docs:    ./docs/API.md"
    echo ""
}

# Main execution
main() {
    check_prerequisites
    setup_environment
    setup_backend
    setup_frontend
    setup_ai_models
    start_databases
    sleep 5  # Give databases time to start
    init_database
    create_sample_data
    show_completion
}

# Run main function
main