"""
User request/response schemas (Pydantic v2)

Aligned with MongoDB collections and problem statement roles.
"""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


class UserBase(BaseModel):
	email: EmailStr
	username: str = Field(min_length=3, max_length=50)
	full_name: str = Field(min_length=2, max_length=100)
	department: Optional[str] = None
	role: str = Field(default="user")  # user, analyst, admin

	@field_validator("role")
	@classmethod
	def validate_role(cls, v: str) -> str:
		allowed = {"user", "analyst", "admin"}
		if v not in allowed:
			raise ValueError(f"role must be one of {sorted(allowed)}")
		return v


class UserCreate(UserBase):
	password: str = Field(min_length=6)


class UserUpdate(BaseModel):
	email: Optional[EmailStr] = None
	full_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
	department: Optional[str] = None
	role: Optional[str] = None
	is_active: Optional[bool] = None

	@field_validator("role")
	@classmethod
	def validate_role_optional(cls, v: Optional[str]) -> Optional[str]:
		if v is None:
			return v
		allowed = {"user", "analyst", "admin"}
		if v not in allowed:
			raise ValueError(f"role must be one of {sorted(allowed)}")
		return v


class UserOut(BaseModel):
	id: str
	email: EmailStr
	username: str
	full_name: str
	role: str
	department: Optional[str] = None
	is_active: bool = True
