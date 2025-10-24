"""
Authentication endpoints for user registration and login
"""
from fastapi import APIRouter, HTTPException, Depends
from motor.motor_asyncio import AsyncIOMotorClient
from jose import jwt, JWTError
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.config import settings
from app.models.mongodb_models import UserCreate, MongoBaseModel
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr

class LoginRequest(BaseModel):
    username: str
    password: str
    
class Token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: EmailStr
    full_name: str
    department: Optional[str] = None
    role: Optional[str] = None

router = APIRouter(tags=["authentication"])  # prefix added in api_router

# MongoDB connection
client = AsyncIOMotorClient(settings.MONGODB_URL)
db = client[settings.MONGODB_DB]
users_collection = db["users"]

@router.post("/register", response_model=Token, status_code=201)
async def register_user(user_data: UserCreate):
    """
    Register a new user.
    
    - **username**: Unique username for the account
    - **email**: Valid email address
    - **password**: Strong password for account security
    - **full_name**: User's full name
    - **department**: Optional department name
    - **role**: Optional user role
    
    Returns a JWT token for immediate authentication.
    """
    # Check if user already exists
    if await users_collection.find_one({"email": user_data.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    if await users_collection.find_one({"username": user_data.username}):
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create new user
    user_dict = user_data.dict()
    user_dict["hashed_password"] = get_password_hash(user_data.password)
    user_dict["created_at"] = datetime.utcnow()
    del user_dict["password"]  # Remove plain password before saving
    
    try:
        await users_collection.insert_one(user_dict)
        
        # Create access token
        access_token = create_access_token(data={"sub": user_data.username})
        
        return Token(access_token=access_token, token_type="bearer")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.post("/login", response_model=Token)
async def login(login_data: LoginRequest):
    """
    Authenticate and get JWT token.
    
    - **username**: Your registered username
    - **password**: Your account password
    
    Returns a JWT token for authentication.
    """
    user = await users_collection.find_one({"username": login_data.username})
    if not user or not verify_password(login_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = create_access_token(data={"sub": login_data.username})
    return Token(access_token=access_token, token_type="bearer")

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Get current authenticated user's information.
    
    Requires a valid JWT token in the Authorization header.
    Returns user profile information excluding sensitive data.
    """
    try:
        token = credentials.credentials
        # Get the username from JWT token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(
                status_code=401,
                detail="Could not validate credentials"
            )
            
        # Get user from database
        user = await users_collection.find_one({"username": username})
        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
            
        # Convert ObjectId to string and prepare response
        return UserResponse(
            id=str(user["_id"]),
            username=user["username"],
            email=user["email"],
            full_name=user["full_name"],
            department=user.get("department"),
            role=user.get("role")
        )
        
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials"
        )
