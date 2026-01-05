"""
技术检测数据模型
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


class AssetType(str, Enum):
    """资产类型"""
    DATABASE = "database"  # 数据库
    BIG_DATA_PLATFORM = "big_data_platform"  # 大数据平台
    CLOUD_STORAGE = "cloud_storage"  # 云存储
    OFFICE_TERMINAL = "office_terminal"  # 办公终端
    MOBILE_DEVICE = "mobile_device"  # 移动设备
    STORAGE_MEDIUM = "storage_medium"  # 存储介质


class ScanStatus(str, Enum):
    """扫描状态"""
    PENDING = "pending"  # 待扫描
    RUNNING = "running"  # 扫描中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"  # 失败


class DataAsset(BaseModel):
    """数据资产"""
    __tablename__ = "data_assets"
    
    asset_name = Column(String(200), nullable=False, comment="资产名称")
    asset_type = Column(SQLEnum(AssetType), nullable=False, comment="资产类型")
    asset_code = Column(String(50), unique=True, nullable=False, index=True, comment="资产代码")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    port = Column(Integer, nullable=True, comment="端口")
    host = Column(String(200), nullable=True, comment="主机")
    database_name = Column(String(100), nullable=True, comment="数据库名")
    connection_string = Column(String(500), nullable=True, comment="连接字符串")
    description = Column(Text, nullable=True, comment="描述")
    classification = Column(String(50), nullable=True, comment="分类分级")
    sensitivity_level = Column(String(50), nullable=True, comment="敏感级别")
    owner = Column(String(100), nullable=True, comment="负责人")
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, comment="组织ID")
    meta_data = Column(JSON, nullable=True, comment="元数据")
    
    # 关联关系
    scan_records = relationship("ScanRecord", back_populates="asset")
    sensitive_data = relationship("SensitiveData", back_populates="asset")


class ScanRecord(BaseModel):
    """扫描记录"""
    __tablename__ = "scan_records"
    
    asset_id = Column(Integer, ForeignKey("data_assets.id"), nullable=False, comment="资产ID")
    scan_type = Column(String(50), nullable=False, comment="扫描类型")
    status = Column(SQLEnum(ScanStatus), default=ScanStatus.PENDING, nullable=False, comment="扫描状态")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    scan_config = Column(JSON, nullable=True, comment="扫描配置")
    scan_result = Column(JSON, nullable=True, comment="扫描结果")
    error_message = Column(Text, nullable=True, comment="错误信息")
    scan_duration = Column(Integer, nullable=True, comment="扫描耗时(秒)")
    
    # 关联关系
    asset = relationship("DataAsset", back_populates="scan_records")


class ComplianceCheck(BaseModel):
    """合规性检查"""
    __tablename__ = "compliance_checks"
    
    check_name = Column(String(200), nullable=False, comment="检查项名称")
    check_code = Column(String(50), nullable=False, comment="检查项代码")
    standard = Column(String(100), nullable=False, comment="标准依据")
    check_type = Column(String(50), nullable=False, comment="检查类型")
    description = Column(Text, nullable=True, comment="描述")
    check_config = Column(JSON, nullable=True, comment="检查配置")
    check_result = Column(JSON, nullable=True, comment="检查结果")
    is_compliant = Column(Boolean, nullable=True, comment="是否合规")
    non_compliance_items = Column(JSON, nullable=True, comment="不合规项")
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=True, comment="评估ID")
    checked_at = Column(DateTime, nullable=True, comment="检查时间")


class SensitiveData(BaseModel):
    """敏感数据"""
    __tablename__ = "sensitive_data"
    
    asset_id = Column(Integer, ForeignKey("data_assets.id"), nullable=False, comment="资产ID")
    data_type = Column(String(100), nullable=False, comment="数据类型")
    data_category = Column(String(100), nullable=True, comment="数据类别")
    location = Column(String(500), nullable=False, comment="位置")
    sample_data = Column(Text, nullable=True, comment="样本数据")
    detection_method = Column(String(50), nullable=False, comment="检测方法: rule/ml")
    confidence = Column(Float, nullable=True, comment="置信度")
    classification = Column(String(50), nullable=True, comment="分类分级")
    is_personal_info = Column(Boolean, default=False, nullable=False, comment="是否个人信息")
    is_important_data = Column(Boolean, default=False, nullable=False, comment="是否重要数据")
    meta_data = Column(JSON, nullable=True, comment="元数据")
    detected_at = Column(DateTime, nullable=False, comment="检测时间")
    
    # 关联关系
    asset = relationship("DataAsset", back_populates="sensitive_data")


class SecurityControlVerification(BaseModel):
    """安全控制验证"""
    __tablename__ = "security_control_verifications"
    
    verification_name = Column(String(200), nullable=False, comment="验证名称")
    control_type = Column(String(50), nullable=False, comment="控制类型")
    asset_id = Column(Integer, ForeignKey("data_assets.id"), nullable=True, comment="资产ID")
    verification_config = Column(JSON, nullable=True, comment="验证配置")
    verification_result = Column(JSON, nullable=True, comment="验证结果")
    is_effective = Column(Boolean, nullable=True, comment="是否有效")
    effectiveness_score = Column(Float, nullable=True, comment="有效性评分")
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=True, comment="评估ID")
    verified_at = Column(DateTime, nullable=True, comment="验证时间")


class Vulnerability(BaseModel):
    """漏洞"""
    __tablename__ = "vulnerabilities"
    
    asset_id = Column(Integer, ForeignKey("data_assets.id"), nullable=True, comment="资产ID")
    vuln_name = Column(String(200), nullable=False, comment="漏洞名称")
    vuln_code = Column(String(50), nullable=True, comment="漏洞编号")
    severity = Column(String(50), nullable=False, comment="严重程度")
    description = Column(Text, nullable=True, comment="描述")
    cve_id = Column(String(50), nullable=True, comment="CVE编号")
    cvss_score = Column(Float, nullable=True, comment="CVSS评分")
    affected_components = Column(JSON, nullable=True, comment="受影响组件")
    remediation = Column(Text, nullable=True, comment="修复建议")
    scan_tool = Column(String(100), nullable=True, comment="扫描工具")
    scan_result_id = Column(String(100), nullable=True, comment="扫描结果ID")
    is_fixed = Column(Boolean, default=False, nullable=False, comment="是否已修复")
    fixed_at = Column(DateTime, nullable=True, comment="修复时间")
    detected_at = Column(DateTime, nullable=False, comment="检测时间")

