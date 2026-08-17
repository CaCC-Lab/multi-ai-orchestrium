from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from .models import UserRole


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str
    role: Optional[UserRole] = Field(default=UserRole.USER)


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None
    role: Optional[UserRole] = None
    mfa_enabled: Optional[bool] = None  # Allow MFA status update


class PasswordChange(BaseModel):
    current_password: str
    new_password: str


class User(UserBase):
    id: int
    is_active: bool
    role: UserRole = Field(default=UserRole.USER)
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    mfa_enabled: bool = False  # Add MFA status to response

    class Config:
        from_attributes = True


class MFASetup(BaseModel):
    totp_code: str


class MFAVerify(BaseModel):
    totp_code: str


class MFABackupVerify(BaseModel):
    backup_code: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordReset(BaseModel):
    token: str
    new_password: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: Optional[str] = None


class RefreshToken(BaseModel):
    refresh_token: str


class ActivityLog(BaseModel):
    id: int
    username: str
    action: str
    timestamp: datetime
    details: Optional[dict] = None
    ip_address: Optional[str] = None

    class Config:
        from_attributes = True
