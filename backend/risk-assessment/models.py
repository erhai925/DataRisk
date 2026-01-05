"""
风险评估数据模型
"""
from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, ForeignKey, Float, Enum as SQLEnum
from sqlalchemy.orm import relationship
from enum import Enum
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import Base
from common.models import BaseModel

# 延迟导入，避免循环依赖
if TYPE_CHECKING:
    from backend.assessment_prep.models import Assessment


class RiskLevel(str, Enum):
    """风险等级"""
    VERY_HIGH = "very_high"  # 极高
    HIGH = "high"  # 高
    MEDIUM = "medium"  # 中
    LOW = "low"  # 低
    VERY_LOW = "very_low"  # 极低


class AssessmentCategory(str, Enum):
    """评估类别"""
    DATA_SECURITY_MANAGEMENT = "data_security_management"  # 数据安全管理
    DATA_PROCESSING_ACTIVITY = "data_processing_activity"  # 数据处理活动安全
    DATA_SECURITY_TECHNOLOGY = "data_security_technology"  # 数据安全技术
    PERSONAL_INFO_PROTECTION = "personal_info_protection"  # 个人信息保护


# ========== 数据安全管理评估 ==========

class SecurityManagementAssessment(BaseModel):
    """数据安全管理评估"""
    __tablename__ = "security_management_assessments"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    
    # 安全管理制度
    policy_system_completeness = Column(Float, nullable=True, comment="制度体系完整性评分")
    policy_implementation_status = Column(JSON, nullable=True, comment="制度落实情况")
    responsibility_system_status = Column(JSON, nullable=True, comment="责任制落实情况")
    
    # 安全组织机构
    org_structure_status = Column(JSON, nullable=True, comment="组织架构状态")
    key_position_compliance = Column(JSON, nullable=True, comment="关键岗位配置合规性")
    separation_of_duties = Column(JSON, nullable=True, comment="职责分离检查")
    
    # 分类分级管理
    classification_status = Column(JSON, nullable=True, comment="分类分级状态")
    core_data_identification = Column(JSON, nullable=True, comment="核心/重要数据标识")
    special_protection_measures = Column(JSON, nullable=True, comment="特殊保护措施")
    
    # 人员安全管理
    personnel_background_check = Column(JSON, nullable=True, comment="人员背景调查")
    security_training_records = Column(JSON, nullable=True, comment="安全培训记录")
    nda_management = Column(JSON, nullable=True, comment="保密协议管理")
    permission_change_tracking = Column(JSON, nullable=True, comment="权限变更跟踪")
    
    # 合作外包管理
    supplier_assessment = Column(JSON, nullable=True, comment="供应商安全评估")
    contract_security_clauses = Column(JSON, nullable=True, comment="合作协议安全条款")
    outsourcing_permission_lifecycle = Column(JSON, nullable=True, comment="外包人员权限生命周期")
    
    # 应急与威胁管理
    emergency_plan_status = Column(JSON, nullable=True, comment="应急预案状态")
    security_incident_history = Column(JSON, nullable=True, comment="历史安全事件")
    
    # 开发运维管理
    code_security_review = Column(JSON, nullable=True, comment="代码安全审查")
    test_data_security = Column(JSON, nullable=True, comment="测试数据安全管理")
    
    # 云数据安全管理
    cloud_provider_assessment = Column(JSON, nullable=True, comment="云服务提供商安全评估")
    cloud_data_security_config = Column(JSON, nullable=True, comment="云上数据安全配置")
    
    overall_score = Column(Float, nullable=True, comment="总体评分")
    risk_level = Column(SQLEnum(RiskLevel), nullable=True, comment="风险等级")
    assessment_result = Column(Text, nullable=True, comment="评估结果")
    
    # 关联关系 - 注释掉以避免跨模块依赖问题
    # Assessment 模型定义在 assessment-prep 模块中，如果需要访问可以通过 assessment_id 查询
    # assessment = relationship("Assessment", foreign_keys=[assessment_id])


# ========== 数据处理活动安全评估 ==========

class DataProcessingActivityAssessment(BaseModel):
    """数据处理活动安全评估"""
    __tablename__ = "data_processing_activity_assessments"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    
    # 数据收集安全
    collection_legality = Column(JSON, nullable=True, comment="数据收集合法性")
    third_party_source_verification = Column(JSON, nullable=True, comment="第三方数据来源验证")
    data_quality_analysis = Column(JSON, nullable=True, comment="数据质量分析")
    
    # 数据存储安全
    storage_location_compliance = Column(JSON, nullable=True, comment="存储位置合规性")
    logical_storage_security = Column(JSON, nullable=True, comment="逻辑存储安全配置")
    storage_medium_security = Column(JSON, nullable=True, comment="存储介质安全管理")
    
    # 数据传输安全
    transmission_encryption = Column(JSON, nullable=True, comment="传输链路加密")
    transmission_protocol_security = Column(JSON, nullable=True, comment="传输协议安全性")
    
    # 数据使用和加工安全
    usage_behavior_analysis = Column(JSON, nullable=True, comment="使用行为分析")
    processing_environment_security = Column(JSON, nullable=True, comment="数据处理环境安全")
    
    # 数据提供安全
    provision_legality = Column(JSON, nullable=True, comment="数据提供合法性")
    recipient_security_assessment = Column(JSON, nullable=True, comment="数据接收方安全评估")
    cross_border_risk_assessment = Column(JSON, nullable=True, comment="出境数据风险评估")
    
    # 数据公开安全
    disclosure_review = Column(JSON, nullable=True, comment="公开范围与内容审查")
    
    # 数据删除安全
    deletion_policy_compliance = Column(JSON, nullable=True, comment="删除策略合规性")
    storage_medium_destruction = Column(JSON, nullable=True, comment="存储介质销毁验证")
    
    overall_score = Column(Float, nullable=True, comment="总体评分")
    risk_level = Column(SQLEnum(RiskLevel), nullable=True, comment="风险等级")
    assessment_result = Column(Text, nullable=True, comment="评估结果")
    
    # 关联关系 - 注释掉以避免跨模块依赖问题
    # Assessment 模型定义在 assessment-prep 模块中，如果需要访问可以通过 assessment_id 查询
    # assessment = relationship("Assessment", foreign_keys=[assessment_id])


# ========== 数据安全技术评估 ==========

class DataSecurityTechnologyAssessment(BaseModel):
    """数据安全技术评估"""
    __tablename__ = "data_security_technology_assessments"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    
    # 网络安全防护
    network_resource_status = Column(JSON, nullable=True, comment="网络资源状态")
    network_isolation_effectiveness = Column(JSON, nullable=True, comment="网络隔离有效性")
    boundary_protection_policy = Column(JSON, nullable=True, comment="边界防护策略")
    
    # 身份鉴别与访问控制
    authentication_strength = Column(JSON, nullable=True, comment="身份认证强度")
    permission_allocation_analysis = Column(JSON, nullable=True, comment="权限分配合理性")
    privileged_account_monitoring = Column(JSON, nullable=True, comment="特权账户监控")
    
    # 监测预警
    anomaly_detection_rules = Column(JSON, nullable=True, comment="异常行为监测规则")
    threat_intelligence = Column(JSON, nullable=True, comment="威胁情报")
    
    # 数据脱敏
    data_masking_policy_compliance = Column(JSON, nullable=True, comment="脱敏策略合规性")
    masking_effectiveness_verification = Column(JSON, nullable=True, comment="脱敏效果验证")
    
    # 数据防泄露
    dlp_policy_config = Column(JSON, nullable=True, comment="DLP策略配置")
    sensitive_data_flow_analysis = Column(JSON, nullable=True, comment="敏感数据流向分析")
    
    # 数据接口安全
    api_security_config = Column(JSON, nullable=True, comment="API安全配置")
    interface_access_control = Column(JSON, nullable=True, comment="接口访问控制")
    
    # 数据备份恢复
    backup_policy_compliance = Column(JSON, nullable=True, comment="备份策略合规性")
    recovery_test_records = Column(JSON, nullable=True, comment="恢复测试记录")
    
    # 安全审计
    audit_log_integrity = Column(JSON, nullable=True, comment="审计日志完整性")
    anomaly_auto_marking = Column(JSON, nullable=True, comment="异常行为自动标记")
    
    overall_score = Column(Float, nullable=True, comment="总体评分")
    risk_level = Column(SQLEnum(RiskLevel), nullable=True, comment="风险等级")
    assessment_result = Column(Text, nullable=True, comment="评估结果")
    
    # 关联关系 - 注释掉以避免跨模块依赖问题
    # Assessment 模型定义在 assessment-prep 模块中，如果需要访问可以通过 assessment_id 查询
    # assessment = relationship("Assessment", foreign_keys=[assessment_id])


# ========== 个人信息保护评估 ==========

class PersonalInfoProtectionAssessment(BaseModel):
    """个人信息保护评估"""
    __tablename__ = "personal_info_protection_assessments"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    
    # 基本原则符合性
    basic_principles_compliance = Column(JSON, nullable=True, comment="个人信息处理基本原则符合性")
    
    # 告知同意机制
    notification_consent_mechanism = Column(JSON, nullable=True, comment="个人信息告知同意机制")
    
    # 敏感个人信息特殊保护
    sensitive_info_special_protection = Column(JSON, nullable=True, comment="敏感个人信息特殊保护措施")
    
    # 个人信息主体权利保障
    subject_rights_guarantee = Column(JSON, nullable=True, comment="个人信息主体权利保障机制")
    
    # 安全事件应急响应
    security_incident_response = Column(JSON, nullable=True, comment="个人信息安全事件应急响应")
    
    # GB/T 39335-2020标准对照
    gbt39335_compliance = Column(JSON, nullable=True, comment="GB/T 39335-2020标准自动对照")
    
    overall_score = Column(Float, nullable=True, comment="总体评分")
    risk_level = Column(SQLEnum(RiskLevel), nullable=True, comment="风险等级")
    assessment_result = Column(Text, nullable=True, comment="评估结果")
    
    # 关联关系 - 注释掉以避免跨模块依赖问题
    # Assessment 模型定义在 assessment-prep 模块中，如果需要访问可以通过 assessment_id 查询
    # assessment = relationship("Assessment", foreign_keys=[assessment_id])


# ========== 风险评估项 ==========

class RiskItem(BaseModel):
    """风险评估项"""
    __tablename__ = "risk_items"
    
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, comment="评估ID")
    category = Column(SQLEnum(AssessmentCategory), nullable=False, comment="评估类别")
    sub_category = Column(String(100), nullable=True, comment="子类别")
    item_name = Column(String(200), nullable=False, comment="评估项名称")
    item_code = Column(String(50), nullable=True, comment="评估项代码")
    description = Column(Text, nullable=True, comment="描述")
    assessment_result = Column(Text, nullable=True, comment="评估结果")
    risk_score = Column(Float, nullable=True, comment="风险评分")
    risk_level = Column(SQLEnum(RiskLevel), nullable=True, comment="风险等级")
    possibility = Column(Float, nullable=True, comment="可能性")
    impact = Column(Float, nullable=True, comment="影响程度")
    evidence = Column(JSON, nullable=True, comment="证据材料")
    assessor_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="评估人")
    assessed_at = Column(DateTime, nullable=True, comment="评估时间")
    
    # 关联关系 - 注释掉以避免跨模块依赖问题
    # 如果需要访问 Assessment，可以通过 assessment_id 直接查询
    # assessment = relationship("Assessment", foreign_keys=[assessment_id], lazy="select")
    # assessor = relationship("User", foreign_keys=[assessor_id], lazy="select")


