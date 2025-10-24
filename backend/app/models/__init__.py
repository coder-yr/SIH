"""
Database models for DPR Assessment System
"""
from datetime import datetime
from typing import Optional, Dict, Any

# Import MongoDB models
from .mongodb_models import (
    MongoBaseModel,
    UserCreate,
    UserUpdate,
    UserInDB,
    User,
    PyObjectId
)

# Re-export models
__all__ = [
    'MongoBaseModel',
    'UserCreate',
    'UserUpdate',
    'UserInDB',
    'User',
    'PyObjectId',
]

# Note: Additional MongoDB models will be implemented as needed
# They have been temporarily removed while migrating from SQLAlchemy to MongoDB