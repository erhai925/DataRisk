"""
通用数据模型
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON
from sqlalchemy.sql import func

from .database import Base


class BaseModel(Base):
    """基础模型类"""
    __abstract__ = True
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False, comment="更新时间")
    created_by = Column(String(100), nullable=True, comment="创建人")
    updated_by = Column(String(100), nullable=True, comment="更新人")
    is_deleted = Column(Boolean, default=False, nullable=False, comment="是否删除")
    deleted_at = Column(DateTime, nullable=True, comment="删除时间")


class User(BaseModel):
    """用户模型"""
    __tablename__ = "users"
    
    username = Column(String(100), unique=True, nullable=False, index=True, comment="用户名")
    email = Column(String(255), unique=True, nullable=False, index=True, comment="邮箱")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    full_name = Column(String(100), nullable=True, comment="姓名")
    phone = Column(String(20), nullable=True, comment="手机号")
    department = Column(String(100), nullable=True, comment="部门")
    role = Column(String(50), nullable=False, default="user", comment="角色")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否激活")
    last_login = Column(DateTime, nullable=True, comment="最后登录时间")


class Organization(BaseModel):
    """组织模型"""
    __tablename__ = "organizations"
    
    name = Column(String(200), nullable=False, comment="组织名称")
    code = Column(String(50), unique=True, nullable=False, index=True, comment="组织代码")
    description = Column(Text, nullable=True, comment="描述")
    address = Column(String(500), nullable=True, comment="地址")
    contact_person = Column(String(100), nullable=True, comment="联系人")
    contact_phone = Column(String(20), nullable=True, comment="联系电话")
    status = Column(String(20), default="active", nullable=False, comment="状态")


class AuditLog(BaseModel):
    """审计日志模型"""
    __tablename__ = "audit_logs"
    
    user_id = Column(Integer, nullable=True, comment="用户ID")
    username = Column(String(100), nullable=True, comment="用户名")
    action = Column(String(100), nullable=False, comment="操作")
    resource_type = Column(String(100), nullable=True, comment="资源类型")
    resource_id = Column(Integer, nullable=True, comment="资源ID")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    user_agent = Column(String(500), nullable=True, comment="用户代理")
    details = Column(JSON, nullable=True, comment="详细信息")
    result = Column(String(20), nullable=True, comment="结果")







