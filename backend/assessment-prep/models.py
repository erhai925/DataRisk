"""
评估准备管理数据模型
"""
from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from enum import Enum
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import Base
from common.models import BaseModel


class AssessmentStatus(str, Enum):
    """评估状态"""
    DRAFT = "draft"  # 草稿
    PREPARING = "preparing"  # 准备中
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"  # 已完成
    CANCELLED = "cancelled"  # 已取消


class AssessmentTarget(BaseModel):
    """评估目标"""
    __tablename__ = "assessment_targets"
    
    name = Column(String(200), nullable=False, comment="评估目标名称")
    description = Column(Text, nullable=True, comment="描述")
    data_types = Column(JSON, nullable=True, comment="数据种类")
    data_scale = Column(String(100), nullable=True, comment="数据规模")
    data_distribution = Column(Text, nullable=True, comment="数据分布")
    processing_activities = Column(JSON, nullable=True, comment="处理活动")
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, comment="组织ID")
    
    # 关联关系
    assessments = relationship("Assessment", back_populates="target")


class AssessmentScope(BaseModel):
    """评估范围"""
    __tablename__ = "assessment_scopes"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    scope_type = Column(String(50), nullable=False, comment="范围类型")
    scope_config = Column(JSON, nullable=False, comment="范围配置")
    boundary_visualization = Column(Text, nullable=True, comment="边界可视化配置")
    
    # 关联关系
    assessment = relationship("Assessment", back_populates="scope")


class AssessmentTeam(BaseModel):
    """评估团队"""
    __tablename__ = "assessment_teams"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    role = Column(String(50), nullable=False, comment="角色: leader/member/contact/external")
    is_third_party = Column(Boolean, default=False, nullable=False, comment="是否第三方机构")
    nda_signed = Column(Boolean, default=False, nullable=False, comment="保密协议是否签署")
    nda_signed_at = Column(DateTime, nullable=True, comment="保密协议签署时间")
    
    # 关联关系
    assessment = relationship("Assessment", back_populates="team_members")
    user = relationship("User", foreign_keys=[user_id])


class AssessmentPlan(BaseModel):
    """评估方案"""
    __tablename__ = "assessment_plans"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    template_id = Column(Integer, nullable=True, comment="模板ID")
    plan_name = Column(String(200), nullable=False, comment="方案名称")
    content = Column(Text, nullable=False, comment="评估内容")
    basis = Column(Text, nullable=True, comment="评估依据")
    methods = Column(Text, nullable=True, comment="评估方法")
    test_plan = Column(JSON, nullable=True, comment="测试方案")
    approval_status = Column(String(50), default="pending", nullable=False, comment="审批状态")
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True, comment="审批人")
    approved_at = Column(DateTime, nullable=True, comment="审批时间")
    
    # 关联关系
    assessment = relationship("Assessment", back_populates="plan")
    approver = relationship("User", foreign_keys=[approved_by])


class ExpertReview(BaseModel):
    """专家评议"""
    __tablename__ = "expert_reviews"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    plan_id = Column(Integer, ForeignKey("assessment_plans.id"), nullable=True, comment="方案ID")
    expert_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="专家ID")
    review_content = Column(Text, nullable=False, comment="评议内容")
    review_result = Column(String(50), nullable=False, comment="评议结果: approved/rejected/modified")
    suggestions = Column(Text, nullable=True, comment="建议")
    reviewed_at = Column(DateTime, nullable=False, comment="评议时间")
    
    # 关联关系
    assessment = relationship("Assessment", back_populates="expert_reviews")
    expert = relationship("User", foreign_keys=[expert_id])


class Assessment(BaseModel):
    """评估主表"""
    __tablename__ = "assessments"
    
    name = Column(String(200), nullable=False, comment="评估名称")
    code = Column(String(50), unique=True, nullable=False, index=True, comment="评估编号")
    target_id = Column(Integer, ForeignKey("assessment_targets.id"), nullable=False, comment="评估目标ID")
    status = Column(SQLEnum(AssessmentStatus), default=AssessmentStatus.DRAFT, nullable=False, comment="评估状态")
    start_date = Column(DateTime, nullable=True, comment="开始时间")
    end_date = Column(DateTime, nullable=True, comment="结束时间")
    description = Column(Text, nullable=True, comment="描述")
    leader_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="评估组长ID")
    
    # 关联关系
    target = relationship("AssessmentTarget", back_populates="assessments")
    scope = relationship("AssessmentScope", back_populates="assessment", uselist=False)
    team_members = relationship("AssessmentTeam", back_populates="assessment")
    plan = relationship("AssessmentPlan", back_populates="assessment", uselist=False)
    expert_reviews = relationship("ExpertReview", back_populates="assessment")
    leader = relationship("User", foreign_keys=[leader_id])







