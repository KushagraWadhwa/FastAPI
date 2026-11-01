from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    name: str = Field(min_length=2, max_length=100, description="User name")
    email: EmailStr
    department: str | None = Field(default=None, max_length=100, description="Department name")

class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    name: str = Field( min_length=2, max_length=100, description="User name")
    email: EmailStr
    department: str | None = Field(default=None, max_length=100, description="Department name")


class UserResponse(BaseModel):    
    id: int
    name: str
    email: EmailStr
    department: str | None = None
    created_at: datetime
    updated_at: datetime