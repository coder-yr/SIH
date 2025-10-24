"""
DPR request/response schemas (Pydantic v2)
"""
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field


class ProjectType(str, Enum):
    road = "road"
    healthcare = "healthcare"
    tourism = "tourism"
    education = "education"
    infrastructure = "infrastructure"
    agriculture = "agriculture"
    other = "other"


class NEState(str, Enum):
    Arunachal_Pradesh = "Arunachal Pradesh"
    Assam = "Assam"
    Manipur = "Manipur"
    Meghalaya = "Meghalaya"
    Mizoram = "Mizoram"
    Nagaland = "Nagaland"
    Sikkim = "Sikkim"
    Tripura = "Tripura"


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


class DPRStatus(str, Enum):
    uploaded = "uploaded"
    processing = "processing"
    analyzed = "analyzed"
    approved = "approved"
    rejected = "rejected"


class DPRCreate(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    description: Optional[str] = None
    project_type: ProjectType
    state: NEState
    district: Optional[str] = None
    estimated_cost: Optional[float] = Field(default=None, ge=0)
    project_duration: Optional[int] = None
    priority: Priority = Priority.medium


class DPRMetaOut(BaseModel):
    id: str
    title: str
    project_type: ProjectType
    state: NEState
    status: DPRStatus
    priority: Priority
    file_name: str
    file_size: int