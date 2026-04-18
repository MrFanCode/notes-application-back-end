from pydantic import BaseModel, EmailStr
from typing import Optional


class UserCreate(BaseModel):

    name: str
    email: EmailStr
    password: str


class UserResponse(BaseModel):

    id: int
    name: str
    email: EmailStr
    is_active: bool

    
    class Config:
        from_attributes = True


class UserUpdate(BaseModel):

    name: Optional[str] = None
    email: Optional[str] = None



class ResetPassword(BaseModel):

    current_pwd: str
    new_pwd: str


class ResetPasswordResponse(BaseModel):

    msg: str
    is_changed: bool

