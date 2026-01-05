"""
通用Pydantic模式
"""
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, EmailStr, Field


class BaseSchema(BaseModel):
    """基础模式类"""
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class UserBase(BaseSchema):
    """用户基础模式"""
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None
    role: str = "user"


class UserCreate(UserBase):
    """创建用户模式"""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseSchema):
    """更新用户模式"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """用户响应模式"""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class Token(BaseSchema):
    """Token模式"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseSchema):
    """Token数据模式"""
    username: Optional[str] = None


class PaginationParams(BaseSchema):
    """分页参数"""
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页数量")


class PaginatedResponse(BaseSchema):
    """分页响应"""
    total: int
    page: int
    page_size: int
    pages: int
    items: list[Any]







