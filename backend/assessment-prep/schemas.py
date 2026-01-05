"""
评估准备管理Pydantic模式
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.schemas import BaseSchema
import models
AssessmentStatus = models.AssessmentStatus


class AssessmentTargetBase(BaseSchema):
    """评估目标基础模式"""
    name: str = Field(..., description="评估目标名称")
    description: Optional[str] = None
    data_types: Optional[List[str]] = None
    data_scale: Optional[str] = None
    data_distribution: Optional[str] = None
    processing_activities: Optional[List[Dict[str, Any]]] = None


class AssessmentTargetCreate(AssessmentTargetBase):
    """创建评估目标"""
    organization_id: Optional[int] = None


class AssessmentTargetResponse(AssessmentTargetBase):
    """评估目标响应"""
    id: int
    organization_id: Optional[int]
    created_at: datetime
    updated_at: datetime


class AssessmentScopeBase(BaseSchema):
    """评估范围基础模式"""
    scope_type: str = Field(..., description="范围类型")
    scope_config: Dict[str, Any] = Field(..., description="范围配置")
    boundary_visualization: Optional[str] = None


class AssessmentScopeCreate(AssessmentScopeBase):
    """创建评估范围"""
    assessment_id: int


class AssessmentScopeResponse(AssessmentScopeBase):
    """评估范围响应"""
    id: int
    assessment_id: int
    created_at: datetime
    updated_at: datetime


class AssessmentTeamBase(BaseSchema):
    """评估团队基础模式"""
    user_id: int
    role: str = Field(..., description="角色: leader/member/contact/external")
    is_third_party: bool = False
    nda_signed: bool = False


class AssessmentTeamCreate(AssessmentTeamBase):
    """创建评估团队成员"""
    assessment_id: int


class AssessmentTeamResponse(AssessmentTeamBase):
    """评估团队响应"""
    id: int
    assessment_id: int
    nda_signed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class AssessmentPlanBase(BaseSchema):
    """评估方案基础模式"""
    plan_name: str = Field(..., description="方案名称")
    content: str = Field(..., description="评估内容")
    basis: Optional[str] = None
    methods: Optional[str] = None
    test_plan: Optional[Dict[str, Any]] = None


class AssessmentPlanCreate(AssessmentPlanBase):
    """创建评估方案"""
    assessment_id: int
    template_id: Optional[int] = None


class AssessmentPlanResponse(AssessmentPlanBase):
    """评估方案响应"""
    id: int
    assessment_id: int
    template_id: Optional[int]
    approval_status: str
    approved_by: Optional[int]
    approved_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class ExpertReviewBase(BaseSchema):
    """专家评议基础模式"""
    review_content: str = Field(..., description="评议内容")
    review_result: str = Field(..., description="评议结果")
    suggestions: Optional[str] = None


class ExpertReviewCreate(ExpertReviewBase):
    """创建专家评议"""
    assessment_id: int
    plan_id: Optional[int] = None
    expert_id: int


class ExpertReviewResponse(ExpertReviewBase):
    """专家评议响应"""
    id: int
    assessment_id: int
    plan_id: Optional[int]
    expert_id: int
    reviewed_at: datetime
    created_at: datetime
    updated_at: datetime


class AssessmentBase(BaseSchema):
    """评估基础模式"""
    name: str = Field(..., description="评估名称")
    code: str = Field(..., description="评估编号")
    target_id: int
    description: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    leader_id: Optional[int] = None


class AssessmentCreate(AssessmentBase):
    """创建评估"""
    pass


class AssessmentUpdate(BaseSchema):
    """更新评估"""
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[AssessmentStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    leader_id: Optional[int] = None


class AssessmentResponse(AssessmentBase):
    """评估响应"""
    id: int
    status: AssessmentStatus
    created_at: datetime
    updated_at: datetime

