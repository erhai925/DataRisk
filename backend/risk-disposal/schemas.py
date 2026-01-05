"""
风险处置Pydantic模式
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.schemas import BaseSchema
import models
TaskStatus = models.TaskStatus


class DisposalSuggestionBase(BaseSchema):
    """处置建议基础模式"""
    suggestion_name: str
    suggestion_code: str
    suggestion_type: str
    description: str
    disposal_measures: Dict[str, Any]
    priority: str
    estimated_cost: Optional[float] = None
    estimated_time: Optional[int] = None
    template_id: Optional[int] = None
    is_standard: bool = False


class DisposalSuggestionCreate(DisposalSuggestionBase):
    """创建处置建议"""
    risk_item_id: Optional[int] = None


class DisposalSuggestionResponse(DisposalSuggestionBase):
    """处置建议响应"""
    id: int
    risk_item_id: Optional[int]
    created_at: datetime
    updated_at: datetime


class DisposalTaskBase(BaseSchema):
    """整改任务基础模式"""
    task_name: str
    task_code: str
    suggestion_id: int
    priority: str
    description: Optional[str] = None
    disposal_plan: Optional[Dict[str, Any]] = None
    start_date: Optional[datetime] = None
    due_date: Optional[datetime] = None


class DisposalTaskCreate(DisposalTaskBase):
    """创建整改任务"""
    assessment_id: int
    risk_item_id: Optional[int] = None
    assignee_id: Optional[int] = None


class DisposalTaskUpdate(BaseSchema):
    """更新整改任务"""
    status: Optional[TaskStatus] = None
    assignee_id: Optional[int] = None
    description: Optional[str] = None
    disposal_plan: Optional[Dict[str, Any]] = None
    start_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    completion_evidence: Optional[Dict[str, Any]] = None


class DisposalTaskResponse(DisposalTaskBase):
    """整改任务响应"""
    id: int
    assessment_id: int
    risk_item_id: Optional[int]
    assignee_id: Optional[int]
    status: TaskStatus
    completed_at: Optional[datetime]
    completion_evidence: Optional[Dict[str, Any]]
    verification_result: Optional[str]
    verified_by: Optional[int]
    verified_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class ResidualRiskAssessmentBase(BaseSchema):
    """残余风险评估基础模式"""
    original_risk_score: float = Field(..., ge=0, le=1)
    residual_risk_score: float = Field(..., ge=0, le=1)
    residual_risk_level: str
    assessment_result: Optional[str] = None
    is_acceptable: Optional[bool] = None


class ResidualRiskAssessmentCreate(ResidualRiskAssessmentBase):
    """创建残余风险评估"""
    task_id: int
    assessment_id: int


class ResidualRiskAssessmentResponse(ResidualRiskAssessmentBase):
    """残余风险评估响应"""
    id: int
    task_id: int
    assessment_id: int
    risk_reduction_rate: Optional[float]
    approved_by: Optional[int]
    approved_at: Optional[datetime]
    assessed_at: datetime
    created_at: datetime
    updated_at: datetime


class SecondaryRiskBase(BaseSchema):
    """次生风险基础模式"""
    risk_name: str
    risk_description: str
    risk_level: str
    possibility: Optional[float] = Field(None, ge=0, le=1)
    impact: Optional[float] = Field(None, ge=0, le=1)
    mitigation_measures: Optional[str] = None


class SecondaryRiskResponse(SecondaryRiskBase):
    """次生风险响应"""
    id: int
    task_id: int
    is_mitigated: bool
    identified_at: datetime
    created_at: datetime
    updated_at: datetime

