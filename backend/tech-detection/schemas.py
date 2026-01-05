"""
技术检测Pydantic模式
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.schemas import BaseSchema
import models
AssetType = models.AssetType
ScanStatus = models.ScanStatus


class DataAssetBase(BaseSchema):
    """数据资产基础模式"""
    asset_name: str = Field(..., description="资产名称")
    asset_type: AssetType
    asset_code: str = Field(..., description="资产代码")
    ip_address: Optional[str] = None
    port: Optional[int] = None
    host: Optional[str] = None
    database_name: Optional[str] = None
    connection_string: Optional[str] = None
    description: Optional[str] = None
    classification: Optional[str] = None
    sensitivity_level: Optional[str] = None
    owner: Optional[str] = None
    organization_id: Optional[int] = None
    meta_data: Optional[Dict[str, Any]] = None


class DataAssetCreate(DataAssetBase):
    """创建数据资产"""
    pass


class DataAssetResponse(DataAssetBase):
    """数据资产响应"""
    id: int
    created_at: datetime
    updated_at: datetime


class ScanConfig(BaseSchema):
    """扫描配置"""
    scan_type: str = Field(..., description="扫描类型")
    scan_options: Optional[Dict[str, Any]] = None


class ScanRecordBase(BaseSchema):
    """扫描记录基础模式"""
    scan_type: str
    status: ScanStatus
    scan_config: Optional[Dict[str, Any]] = None
    scan_result: Optional[Dict[str, Any]] = None


class ScanRecordResponse(ScanRecordBase):
    """扫描记录响应"""
    id: int
    asset_id: int
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    error_message: Optional[str]
    scan_duration: Optional[int]
    created_at: datetime
    updated_at: datetime


class ComplianceCheckBase(BaseSchema):
    """合规性检查基础模式"""
    check_name: str
    check_code: str
    standard: str
    check_type: str
    description: Optional[str] = None
    check_config: Optional[Dict[str, Any]] = None


class ComplianceCheckCreate(ComplianceCheckBase):
    """创建合规性检查"""
    assessment_id: Optional[int] = None


class ComplianceCheckResponse(ComplianceCheckBase):
    """合规性检查响应"""
    id: int
    check_result: Optional[Dict[str, Any]]
    is_compliant: Optional[bool]
    non_compliance_items: Optional[Dict[str, Any]]
    assessment_id: Optional[int]
    checked_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class SensitiveDataBase(BaseSchema):
    """敏感数据基础模式"""
    data_type: str
    data_category: Optional[str] = None
    location: str
    sample_data: Optional[str] = None
    detection_method: str
    confidence: Optional[float] = None
    classification: Optional[str] = None
    is_personal_info: bool = False
    is_important_data: bool = False
    meta_data: Optional[Dict[str, Any]] = None


class SensitiveDataResponse(SensitiveDataBase):
    """敏感数据响应"""
    id: int
    asset_id: int
    detected_at: datetime
    created_at: datetime
    updated_at: datetime


class SensitiveDataDetectionConfig(BaseSchema):
    """敏感数据检测配置"""
    asset_ids: Optional[List[int]] = None
    detection_method: str = "rule"
    detection_rules: Optional[Dict[str, Any]] = None


class SecurityControlVerificationBase(BaseSchema):
    """安全控制验证基础模式"""
    verification_name: str
    control_type: str
    asset_id: Optional[int] = None
    verification_config: Optional[Dict[str, Any]] = None


class SecurityControlVerificationCreate(SecurityControlVerificationBase):
    """创建安全控制验证"""
    assessment_id: Optional[int] = None


class SecurityControlVerificationResponse(SecurityControlVerificationBase):
    """安全控制验证响应"""
    id: int
    verification_result: Optional[Dict[str, Any]]
    is_effective: Optional[bool]
    effectiveness_score: Optional[float]
    assessment_id: Optional[int]
    verified_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class VulnerabilityBase(BaseSchema):
    """漏洞基础模式"""
    vuln_name: str
    vuln_code: Optional[str] = None
    severity: str
    description: Optional[str] = None
    cve_id: Optional[str] = None
    cvss_score: Optional[float] = None
    affected_components: Optional[Dict[str, Any]] = None
    remediation: Optional[str] = None
    scan_tool: Optional[str] = None
    scan_result_id: Optional[str] = None


class VulnerabilityResponse(VulnerabilityBase):
    """漏洞响应"""
    id: int
    asset_id: Optional[int]
    is_fixed: bool
    fixed_at: Optional[datetime]
    detected_at: datetime
    created_at: datetime
    updated_at: datetime

