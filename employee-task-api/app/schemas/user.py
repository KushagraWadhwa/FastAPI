from datetime import datetime
from enum import Enum
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserType(str, Enum):
    admin = "ADMIN"
    manager = "MANAGER"
    employee = "EMPLOYEE"

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 900

class RefreshRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    refresh_token: str

class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(max_length=20, description="Password")

class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    name: str = Field(min_length=2, max_length=100, description="User name")
    email: EmailStr
    # role: UserType = Field(default=UserType.employee, description="User Type")
    password: str = Field(min_length=8, max_length=20, description="Password")
    department: str | None = Field(default=None, max_length=100, description="Department name")

class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    name: str = Field( min_length=2, max_length=100, description="User name")
    email: EmailStr
    # role: UserType = Field(default=UserType.employee, description="User Type")
    # password: str = Field(max_length=20, description="Password")
    department: str | None = Field(default=None, max_length=100, description="Department name")


class UserResponse(BaseModel):    
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: UserType
    department: str | None = None
    created_at: datetime
    updated_at: datetime