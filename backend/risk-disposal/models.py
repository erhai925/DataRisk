"""
风险处置数据模型
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, ForeignKey, Float, Enum as SQLEnum
from sqlalchemy.orm import relationship
from enum import Enum
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import Base
from common.models import BaseModel


class DisposalStatus(str, Enum):
    """处置状态"""
    PENDING = "pending"  # 待处置
    IN_PROGRESS = "in_progress"  # 处置中
    COMPLETED = "completed"  # 已完成
    VERIFIED = "verified"  # 已验证
    CANCELLED = "cancelled"  # 已取消


class TaskStatus(str, Enum):
    """任务状态"""
    PENDING = "pending"  # 待处理
    ASSIGNED = "assigned"  # 已分配
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"  # 已完成
    VERIFIED = "verified"  # 已审核
    REJECTED = "rejected"  # 已拒绝


class DisposalSuggestion(BaseModel):
    """处置建议"""
    __tablename__ = "disposal_suggestions"
    
    suggestion_name = Column(String(200), nullable=False, comment="建议名称")
    suggestion_code = Column(String(50), unique=True, nullable=False, index=True, comment="建议代码")
    risk_item_id = Column(Integer, ForeignKey("risk_items.id"), nullable=True, comment="风险项ID")
    suggestion_type = Column(String(50), nullable=False, comment="建议类型")
    description = Column(Text, nullable=False, comment="描述")
    disposal_measures = Column(JSON, nullable=False, comment="处置措施")
    priority = Column(String(20), nullable=False, comment="优先级")
    estimated_cost = Column(Float, nullable=True, comment="预估成本")
    estimated_time = Column(Integer, nullable=True, comment="预估时间(天)")
    template_id = Column(Integer, nullable=True, comment="模板ID")
    is_standard = Column(Boolean, default=False, nullable=False, comment="是否标准建议")
    
    # 关联关系
    disposal_tasks = relationship("DisposalTask", back_populates="suggestion")


class DisposalTask(BaseModel):
    """整改任务"""
    __tablename__ = "disposal_tasks"
    
    task_name = Column(String(200), nullable=False, comment="任务名称")
    task_code = Column(String(50), unique=True, nullable=False, index=True, comment="任务编号")
    suggestion_id = Column(Integer, ForeignKey("disposal_suggestions.id"), nullable=False, comment="建议ID")
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    risk_item_id = Column(Integer, ForeignKey("risk_items.id"), nullable=True, comment="风险项ID")
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="负责人ID")
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING, nullable=False, comment="任务状态")
    priority = Column(String(20), nullable=False, comment="优先级")
    description = Column(Text, nullable=True, comment="描述")
    disposal_plan = Column(JSON, nullable=True, comment="处置计划")
    start_date = Column(DateTime, nullable=True, comment="开始时间")
    due_date = Column(DateTime, nullable=True, comment="截止时间")
    completed_at = Column(DateTime, nullable=True, comment="完成时间")
    completion_evidence = Column(JSON, nullable=True, comment="完成证据")
    verification_result = Column(Text, nullable=True, comment="审核结果")
    verified_by = Column(Integer, ForeignKey("users.id"), nullable=True, comment="审核人")
    verified_at = Column(DateTime, nullable=True, comment="审核时间")
    
    # 关联关系
    suggestion = relationship("DisposalSuggestion", back_populates="disposal_tasks")
    assignee = relationship("User", foreign_keys=[assignee_id])
    verifier = relationship("User", foreign_keys=[verified_by])


class ResidualRiskAssessment(BaseModel):
    """残余风险评估"""
    __tablename__ = "residual_risk_assessments"
    
    task_id = Column(Integer, ForeignKey("disposal_tasks.id"), nullable=False, comment="任务ID")
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    original_risk_score = Column(Float, nullable=False, comment="原始风险评分")
    residual_risk_score = Column(Float, nullable=False, comment="残余风险评分")
    risk_reduction_rate = Column(Float, nullable=True, comment="风险降低率")
    residual_risk_level = Column(String(50), nullable=False, comment="残余风险等级")
    assessment_result = Column(Text, nullable=True, comment="评估结果")
    is_acceptable = Column(Boolean, nullable=True, comment="是否可接受")
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True, comment="审批人")
    approved_at = Column(DateTime, nullable=True, comment="审批时间")
    assessed_at = Column(DateTime, nullable=False, comment="评估时间")
    
    # 关联关系
    task = relationship("DisposalTask", foreign_keys=[task_id])
    approver = relationship("User", foreign_keys=[approved_by])


class SecondaryRisk(BaseModel):
    """次生风险"""
    __tablename__ = "secondary_risks"
    
    task_id = Column(Integer, ForeignKey("disposal_tasks.id"), nullable=False, comment="任务ID")
    risk_name = Column(String(200), nullable=False, comment="风险名称")
    risk_description = Column(Text, nullable=False, comment="风险描述")
    risk_level = Column(String(50), nullable=False, comment="风险等级")
    possibility = Column(Float, nullable=True, comment="可能性")
    impact = Column(Float, nullable=True, comment="影响程度")
    mitigation_measures = Column(Text, nullable=True, comment="缓解措施")
    is_mitigated = Column(Boolean, default=False, nullable=False, comment="是否已缓解")
    identified_at = Column(DateTime, nullable=False, comment="识别时间")
    
    # 关联关系
    task = relationship("DisposalTask", foreign_keys=[task_id])







