from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict
from decimal import Decimal


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    phone: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    password: str
    role_id: int
    referral_code: Optional[str] = None  # For MLM recruitment


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: Optional[bool] = None


class UserPasswordUpdate(BaseModel):
    current_password: str
    new_password: str


class UserInDBBase(UserBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    role_id: int
    is_active: bool
    is_superuser: bool
    is_verified: bool
    referral_code: Optional[str] = None
    recruited_by_id: Optional[int] = None
    total_selling_income: Decimal = Decimal("0")
    total_override_income: Decimal = Decimal("0")
    total_paid_out: Decimal = Decimal("0")
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None


class User(UserInDBBase):
    pass


class UserWithTeam(UserInDBBase):
    downline_count: int = 0
    direct_recruits: List['User'] = []


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    referral_code: str
    total_selling_income: Decimal = Decimal("0")
    total_override_income: Decimal = Decimal("0")
    created_at: datetime


# Update forward references
UserWithTeam.model_rebuild()