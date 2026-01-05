"""
风险分析数据模型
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


class RiskLevel(str, Enum):
    """风险等级"""
    VERY_HIGH = "very_high"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    VERY_LOW = "very_low"


class RiskAnalysis(BaseModel):
    """风险分析"""
    __tablename__ = "risk_analyses"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    analysis_name = Column(String(200), nullable=False, comment="分析名称")
    analysis_type = Column(String(50), nullable=False, comment="分析类型")
    risk_matrix_config = Column(JSON, nullable=True, comment="风险矩阵配置")
    risk_thresholds = Column(JSON, nullable=True, comment="风险等级阈值")
    overall_risk_score = Column(Float, nullable=True, comment="总体风险评分")
    overall_risk_level = Column(SQLEnum(RiskLevel), nullable=True, comment="总体风险等级")
    risk_summary = Column(Text, nullable=True, comment="风险摘要")
    analysis_result = Column(JSON, nullable=True, comment="分析结果")
    analyzed_at = Column(DateTime, nullable=True, comment="分析时间")
    
    # 关联关系
    risk_items = relationship("RiskItemAnalysis", back_populates="analysis")
    risk_relationships = relationship("RiskRelationship", back_populates="analysis")


class RiskItemAnalysis(BaseModel):
    """风险项分析"""
    __tablename__ = "risk_item_analyses"
    
    analysis_id = Column(Integer, ForeignKey("risk_analyses.id"), nullable=False, comment="分析ID")
    risk_item_id = Column(Integer, ForeignKey("risk_items.id"), nullable=False, comment="风险项ID")
    possibility = Column(Float, nullable=False, comment="可能性")
    impact = Column(Float, nullable=False, comment="影响程度")
    risk_score = Column(Float, nullable=False, comment="风险评分")
    risk_level = Column(SQLEnum(RiskLevel), nullable=False, comment="风险等级")
    risk_description = Column(Text, nullable=True, comment="风险描述")
    contributing_factors = Column(JSON, nullable=True, comment="影响因素")
    
    # 关联关系
    analysis = relationship("RiskAnalysis", back_populates="risk_items")


class RiskRelationship(BaseModel):
    """风险关联关系"""
    __tablename__ = "risk_relationships"
    
    analysis_id = Column(Integer, ForeignKey("risk_analyses.id"), nullable=False, comment="分析ID")
    source_risk_id = Column(Integer, ForeignKey("risk_items.id"), nullable=False, comment="源风险ID")
    target_risk_id = Column(Integer, ForeignKey("risk_items.id"), nullable=False, comment="目标风险ID")
    relationship_type = Column(String(50), nullable=False, comment="关联类型")
    relationship_strength = Column(Float, nullable=True, comment="关联强度")
    relationship_description = Column(Text, nullable=True, comment="关联描述")
    
    # 关联关系
    analysis = relationship("RiskAnalysis", back_populates="risk_relationships")


class ComplianceGapAnalysis(BaseModel):
    """合规差距分析"""
    __tablename__ = "compliance_gap_analyses"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    standard_name = Column(String(200), nullable=False, comment="标准名称")
    standard_version = Column(String(50), nullable=True, comment="标准版本")
    gap_items = Column(JSON, nullable=False, comment="差距项")
    compliance_rate = Column(Float, nullable=True, comment="合规率")
    gap_summary = Column(Text, nullable=True, comment="差距摘要")
    improvement_suggestions = Column(JSON, nullable=True, comment="改进建议")
    analyzed_at = Column(DateTime, nullable=True, comment="分析时间")


class RiskTrendAnalysis(BaseModel):
    """风险趋势分析"""
    __tablename__ = "risk_trend_analyses"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    trend_type = Column(String(50), nullable=False, comment="趋势类型")
    time_period = Column(String(50), nullable=False, comment="时间周期")
    trend_data = Column(JSON, nullable=False, comment="趋势数据")
    trend_description = Column(Text, nullable=True, comment="趋势描述")
    risk_evolution_path = Column(JSON, nullable=True, comment="风险演变路径")
    analyzed_at = Column(DateTime, nullable=True, comment="分析时间")







