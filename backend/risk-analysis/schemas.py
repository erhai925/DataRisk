"""
风险分析Pydantic模式
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.schemas import BaseSchema
import models
RiskLevel = models.RiskLevel


class RiskAnalysisBase(BaseSchema):
    """风险分析基础模式"""
    analysis_name: str
    analysis_type: str
    risk_matrix_config: Optional[Dict[str, Any]] = None
    risk_thresholds: Optional[Dict[str, Any]] = None


class RiskAnalysisCreate(RiskAnalysisBase):
    """创建风险分析"""
    assessment_id: int


class RiskAnalysisResponse(RiskAnalysisBase):
    """风险分析响应"""
    id: int
    assessment_id: int
    overall_risk_score: Optional[float]
    overall_risk_level: Optional[str]  # 改为字符串类型，避免枚举序列化问题
    risk_summary: Optional[str]
    analysis_result: Optional[Dict[str, Any]]
    analyzed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    @classmethod
    def from_orm(cls, obj):
        """从ORM对象创建响应对象"""
        from datetime import datetime
        import json
        
        # 处理 datetime 对象，转换为 ISO 格式字符串
        def serialize_datetime(dt):
            if dt is None:
                return None
            if isinstance(dt, datetime):
                return dt.isoformat()
            return dt
        
        # 处理 JSON 字段，确保是字典而不是字符串
        def ensure_dict(value):
            if value is None:
                return None
            if isinstance(value, str):
                try:
                    return json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    return value
            if isinstance(value, dict):
                return value
            return value
        
        data = {
            "id": obj.id,
            "assessment_id": obj.assessment_id,
            "analysis_name": obj.analysis_name,
            "analysis_type": obj.analysis_type,
            "risk_matrix_config": ensure_dict(obj.risk_matrix_config),
            "risk_thresholds": ensure_dict(obj.risk_thresholds),
            "overall_risk_score": obj.overall_risk_score,
            "overall_risk_level": obj.overall_risk_level.value if obj.overall_risk_level else None,
            "risk_summary": obj.risk_summary,
            "analysis_result": ensure_dict(obj.analysis_result),
            "analyzed_at": serialize_datetime(obj.analyzed_at),
            "created_at": serialize_datetime(obj.created_at),
            "updated_at": serialize_datetime(obj.updated_at),
        }
        return cls(**data)


class RiskItemAnalysisBase(BaseSchema):
    """风险项分析基础模式"""
    risk_item_id: int
    possibility: float = Field(..., ge=0, le=1)
    impact: float = Field(..., ge=0, le=1)
    risk_score: float
    risk_level: RiskLevel
    risk_description: Optional[str] = None
    contributing_factors: Optional[Dict[str, Any]] = None


class RiskItemAnalysisResponse(RiskItemAnalysisBase):
    """风险项分析响应"""
    id: int
    analysis_id: int
    created_at: datetime
    updated_at: datetime


class RiskRelationshipBase(BaseSchema):
    """风险关联关系基础模式"""
    source_risk_id: int
    target_risk_id: int
    relationship_type: str
    relationship_strength: Optional[float] = None
    relationship_description: Optional[str] = None


class RiskRelationshipResponse(RiskRelationshipBase):
    """风险关联关系响应"""
    id: int
    analysis_id: int
    created_at: datetime
    updated_at: datetime


class ComplianceGapAnalysisBase(BaseSchema):
    """合规差距分析基础模式"""
    standard_name: str
    standard_version: Optional[str] = None
    gap_items: Dict[str, Any]
    improvement_suggestions: Optional[Dict[str, Any]] = None


class ComplianceGapAnalysisCreate(ComplianceGapAnalysisBase):
    """创建合规差距分析"""
    assessment_id: int


class ComplianceGapAnalysisResponse(ComplianceGapAnalysisBase):
    """合规差距分析响应"""
    id: int
    assessment_id: int
    compliance_rate: Optional[float]
    gap_summary: Optional[str]
    analyzed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class RiskTrendAnalysisBase(BaseSchema):
    """风险趋势分析基础模式"""
    trend_type: str
    time_period: str
    trend_data: Dict[str, Any]
    risk_evolution_path: Optional[Dict[str, Any]] = None


class RiskTrendAnalysisCreate(RiskTrendAnalysisBase):
    """创建风险趋势分析"""
    assessment_id: int


class RiskTrendAnalysisResponse(RiskTrendAnalysisBase):
    """风险趋势分析响应"""
    id: int
    assessment_id: int
    trend_description: Optional[str]
    analyzed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

