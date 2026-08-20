from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from app.users.enums import AccountStatus, UserRole

class RegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    email: str
    role: UserRole
    status: AccountStatus

class LoginRequest(BaseModel):
    email : str
    password :str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str  = "bearer"

