"""
MongoDB data models and schemas for DPR Assessment System
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from bson import ObjectId

from pydantic.json_schema import JsonSchemaValue
from typing import Any, Annotated

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema: Any, handler: Any) -> JsonSchemaValue:
        return {"type": "string"}

class MongoBaseModel(BaseModel):
    id: Annotated[PyObjectId, Field(default_factory=PyObjectId, alias="_id")]

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str}
    }

# User Models
class UserCreate(BaseModel):
    email: str
    username: str
    full_name: str
    password: str
    department: Optional[str] = None
    role: str = "user"  # user, analyst, admin

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "username": "john_doe",
                "full_name": "John Doe",
                "password": "strongpassword123",
                "department": "Engineering",
                "role": "user"
            }
        }

class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    department: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

class UserInDB(MongoBaseModel):
    email: str
    username: str
    full_name: str
    hashed_password: str
    department: Optional[str] = None
    role: str = "user"
    is_active: bool = True
    is_superuser: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

class User(MongoBaseModel):
    email: str
    username: str
    full_name: str
    department: Optional[str] = None
    role: str = "user"
    is_active: bool = True
    created_at: datetime
    full_name: str
    hashed_password: str
    is_active: bool = True
    is_superuser: bool = False
    department: Optional[str] = None
    role: str = "user"  # user, analyst, admin
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

# DPR Document Models
class DPRDocumentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    project_type: str
    state: str
    district: Optional[str] = None
    estimated_cost: Optional[float] = None
    project_duration: Optional[int] = None  # in months
    priority: str = "medium"

class DPRDocument(MongoBaseModel):
    title: str
    description: Optional[str] = None
    file_name: str
    file_path: str
    file_size: int
    file_type: str
    
    # Project details
    project_type: str
    state: str
    district: Optional[str] = None
    estimated_cost: Optional[float] = None
    project_duration: Optional[int] = None
    
    # Status tracking
    status: str = "uploaded"  # uploaded, processing, analyzed, approved, rejected
    priority: str = "medium"  # low, medium, high, urgent
    
    # Metadata
    uploaded_by: PyObjectId
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # File content (stored as GridFS reference)
    file_content_id: Optional[PyObjectId] = None
    
    # Extracted text content
    extracted_text: Optional[str] = None
    text_extraction_status: str = "pending"  # pending, completed, failed

# Analysis Models
class DPRAnalysisCreate(BaseModel):
    document_id: PyObjectId
    completeness_score: float
    technical_feasibility_score: float
    compliance_score: float
    overall_score: float
    missing_sections: Optional[List[str]] = []
    inconsistencies: Optional[List[Dict[str, Any]]] = []
    recommendations: Optional[List[str]] = []

class DPRAnalysis(MongoBaseModel):
    document_id: PyObjectId
    
    # Scores (0-100)
    completeness_score: float
    technical_feasibility_score: float
    compliance_score: float
    overall_score: float
    
    # Analysis results
    missing_sections: List[str] = []
    inconsistencies: List[Dict[str, Any]] = []
    recommendations: List[str] = []
    
    # Extracted information
    extracted_data: Dict[str, Any] = {}
    
    # Processing metadata
    processing_time: Optional[float] = None
    ai_models_used: List[str] = []
    
    # Timestamps
    analyzed_by: PyObjectId
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Risk Assessment Models
class RiskAssessmentCreate(BaseModel):
    document_id: PyObjectId
    cost_overrun_risk: float
    timeline_delay_risk: float
    environmental_risk: float
    resource_shortage_risk: float
    technical_risk: float
    overall_risk_score: float

class RiskAssessment(MongoBaseModel):
    document_id: PyObjectId
    
    # Risk scores (0-100)
    cost_overrun_risk: float
    timeline_delay_risk: float
    environmental_risk: float
    resource_shortage_risk: float
    technical_risk: float
    overall_risk_score: float
    
    # Risk categories
    risk_category: str  # low, medium, high, critical
    
    # Detailed analysis
    risk_factors: Dict[str, Any] = {}
    mitigation_strategies: List[str] = []
    similar_projects: List[Dict[str, Any]] = []
    
    # Predictions
    predicted_cost_variance: Optional[float] = None
    predicted_timeline_variance: Optional[float] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Compliance Check Models
class ComplianceCheck(MongoBaseModel):
    document_id: PyObjectId
    
    # Compliance scores
    guideline_compliance_score: float
    regulatory_compliance_score: float
    environmental_compliance_score: float
    financial_compliance_score: float
    overall_compliance_score: float
    
    # Status
    compliance_status: str  # compliant, non_compliant, partial
    
    # Results
    passed_checks: List[Dict[str, Any]] = []
    failed_checks: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Audit Log Models
class AuditLog(MongoBaseModel):
    user_id: Optional[PyObjectId] = None
    action: str
    resource_type: str
    resource_id: Optional[PyObjectId] = None
    details: Dict[str, Any] = {}
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Response Models
class DPRDocumentResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    file_name: str
    file_size: int
    project_type: str
    state: str
    district: Optional[str] = None
    estimated_cost: Optional[float] = None
    status: str
    priority: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class DPRAnalysisResponse(BaseModel):
    id: str
    document_id: str
    completeness_score: float
    technical_feasibility_score: float
    compliance_score: float
    overall_score: float
    missing_sections: List[str]
    inconsistencies: List[Dict[str, Any]]
    recommendations: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    full_name: str
    is_active: bool
    department: Optional[str] = None
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True