from pydantic import BaseModel, EmailStr
from enum import Enum
from datetime import datetime
from typing import Optional


class UserRole(str, Enum):
    USER = 'user'
    ADMIN = 'admin'
    
    
class UserBase(BaseModel):
    username: str
    email: EmailStr
    
    
class UserCreate(UserBase):
    password: str
    role: UserRole = UserRole.USER
    
    
class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[UserRole] = None
    
    
class User(UserBase):
    id: int
    role: UserRole
    created_at: datetime
    
    
    class Config:
        from_attributes = True
        
        
class LoginRequest(BaseModel):
    username: str
    passwordd: str
    
    
class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class AdvertisementBase(BaseModel):
    title: str
    description: Optional[str] = None
    price: int
    
    
class AdvertisementCreate(AdvertisementBase):
    pass


class AdvertisementUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[int] = None
    author: Optional[str] = None
    
    
class Advertisement(AdvertisementBase):
    id: int
    author: str
    author_id: int
    created_at: datetime
    
    
    class Config:
        from_attributes = True