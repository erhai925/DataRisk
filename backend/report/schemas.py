"""
报告管理Pydantic模式
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.schemas import BaseSchema
import models
ReportStatus = models.ReportStatus
ReportType = models.ReportType


class ReportTemplateBase(BaseSchema):
    """报告模板基础模式"""
    template_name: str
    template_code: str
    report_type: ReportType
    standard: Optional[str] = None
    template_content: str
    template_config: Optional[Dict[str, Any]] = None
    is_standard: bool = False
    is_default: bool = False
    version: Optional[str] = None


class ReportTemplateCreate(ReportTemplateBase):
    """创建报告模板"""
    pass


class ReportTemplateResponse(ReportTemplateBase):
    """报告模板响应"""
    id: int
    created_at: datetime
    updated_at: datetime


class ReportBase(BaseSchema):
    """报告基础模式"""
    report_name: str
    report_code: str
    report_type: ReportType
    template_id: int
    visualization_config: Optional[Dict[str, Any]] = None


class ReportCreate(ReportBase):
    """创建报告"""
    assessment_id: int


class ReportResponse(ReportBase):
    """报告响应"""
    id: int
    assessment_id: int
    status: ReportStatus
    report_content: Optional[str]
    report_data: Optional[Dict[str, Any]]
    file_path: Optional[str]
    file_format: Optional[str]
    file_size: Optional[int]
    generated_at: Optional[datetime]
    published_at: Optional[datetime]
    published_by: Optional[int]
    version: Optional[str]
    parent_report_id: Optional[int]
    created_at: datetime
    updated_at: datetime


class ReportVisualizationBase(BaseSchema):
    """报告可视化基础模式"""
    visualization_type: str
    visualization_name: str
    visualization_config: Dict[str, Any]
    visualization_data: Optional[Dict[str, Any]] = None
    chart_type: Optional[str] = None


class ReportVisualizationResponse(ReportVisualizationBase):
    """报告可视化响应"""
    id: int
    report_id: int
    created_at: datetime
    updated_at: datetime

