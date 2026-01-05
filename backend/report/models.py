"""
报告管理数据模型
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from enum import Enum
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import Base
from common.models import BaseModel


class ReportStatus(str, Enum):
    """报告状态"""
    DRAFT = "draft"  # 草稿
    GENERATING = "generating"  # 生成中
    COMPLETED = "completed"  # 已完成
    PUBLISHED = "published"  # 已发布


class ReportType(str, Enum):
    """报告类型"""
    ASSESSMENT_REPORT = "assessment_report"  # 评估报告
    RISK_ANALYSIS_REPORT = "risk_analysis_report"  # 风险分析报告
    COMPLIANCE_REPORT = "compliance_report"  # 合规报告
    DISPOSAL_REPORT = "disposal_report"  # 处置报告


class ReportTemplate(BaseModel):
    """报告模板"""
    __tablename__ = "report_templates"
    
    template_name = Column(String(200), nullable=False, comment="模板名称")
    template_code = Column(String(50), unique=True, nullable=False, index=True, comment="模板代码")
    report_type = Column(SQLEnum(ReportType), nullable=False, comment="报告类型")
    standard = Column(String(100), nullable=True, comment="标准依据")
    template_content = Column(Text, nullable=False, comment="模板内容")
    template_config = Column(JSON, nullable=True, comment="模板配置")
    is_standard = Column(Boolean, default=False, nullable=False, comment="是否标准模板")
    is_default = Column(Boolean, default=False, nullable=False, comment="是否默认模板")
    version = Column(String(20), nullable=True, comment="版本号")
    
    # 关联关系
    reports = relationship("Report", back_populates="template")


class Report(BaseModel):
    """报告"""
    __tablename__ = "reports"
    
    report_name = Column(String(200), nullable=False, comment="报告名称")
    report_code = Column(String(50), unique=True, nullable=False, index=True, comment="报告编号")
    report_type = Column(SQLEnum(ReportType), nullable=False, comment="报告类型")
    template_id = Column(Integer, ForeignKey("report_templates.id"), nullable=False, comment="模板ID")
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    status = Column(SQLEnum(ReportStatus), default=ReportStatus.DRAFT, nullable=False, comment="报告状态")
    report_content = Column(Text, nullable=True, comment="报告内容")
    report_data = Column(JSON, nullable=True, comment="报告数据")
    visualization_config = Column(JSON, nullable=True, comment="可视化配置")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_format = Column(String(20), nullable=True, comment="文件格式: word/pdf")
    file_size = Column(Integer, nullable=True, comment="文件大小(字节)")
    generated_at = Column(DateTime, nullable=True, comment="生成时间")
    published_at = Column(DateTime, nullable=True, comment="发布时间")
    published_by = Column(Integer, ForeignKey("users.id"), nullable=True, comment="发布人")
    version = Column(String(20), nullable=True, comment="版本号")
    parent_report_id = Column(Integer, ForeignKey("reports.id"), nullable=True, comment="父报告ID")
    
    # 关联关系
    template = relationship("ReportTemplate", back_populates="reports")
    parent_report = relationship("Report", remote_side="Report.id")
    publisher = relationship("User", foreign_keys=[published_by])


class ReportVisualization(BaseModel):
    """报告可视化"""
    __tablename__ = "report_visualizations"
    
    report_id = Column(Integer, ForeignKey("reports.id"), nullable=False, comment="报告ID")
    visualization_type = Column(String(50), nullable=False, comment="可视化类型")
    visualization_name = Column(String(200), nullable=False, comment="可视化名称")
    visualization_config = Column(JSON, nullable=False, comment="可视化配置")
    visualization_data = Column(JSON, nullable=True, comment="可视化数据")
    chart_type = Column(String(50), nullable=True, comment="图表类型")
    
    # 关联关系
    report = relationship("Report", foreign_keys=[report_id])







