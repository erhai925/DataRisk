"""
风险评估Pydantic模式
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.schemas import BaseSchema
import models
RiskLevel = models.RiskLevel
AssessmentCategory = models.AssessmentCategory


class SecurityManagementAssessmentBase(BaseSchema):
    """数据安全管理评估基础模式"""
    policy_system_completeness: Optional[float] = None
    policy_implementation_status: Optional[Dict[str, Any]] = None
    responsibility_system_status: Optional[Dict[str, Any]] = None
    org_structure_status: Optional[Dict[str, Any]] = None
    key_position_compliance: Optional[Dict[str, Any]] = None
    separation_of_duties: Optional[Dict[str, Any]] = None
    classification_status: Optional[Dict[str, Any]] = None
    core_data_identification: Optional[Dict[str, Any]] = None
    special_protection_measures: Optional[Dict[str, Any]] = None
    personnel_background_check: Optional[Dict[str, Any]] = None
    security_training_records: Optional[Dict[str, Any]] = None
    nda_management: Optional[Dict[str, Any]] = None
    permission_change_tracking: Optional[Dict[str, Any]] = None
    supplier_assessment: Optional[Dict[str, Any]] = None
    contract_security_clauses: Optional[Dict[str, Any]] = None
    outsourcing_permission_lifecycle: Optional[Dict[str, Any]] = None
    emergency_plan_status: Optional[Dict[str, Any]] = None
    security_incident_history: Optional[Dict[str, Any]] = None
    code_security_review: Optional[Dict[str, Any]] = None
    test_data_security: Optional[Dict[str, Any]] = None
    cloud_provider_assessment: Optional[Dict[str, Any]] = None
    cloud_data_security_config: Optional[Dict[str, Any]] = None


class SecurityManagementAssessmentCreate(SecurityManagementAssessmentBase):
    """创建数据安全管理评估"""
    assessment_id: int


class SecurityManagementAssessmentResponse(SecurityManagementAssessmentBase):
    """数据安全管理评估响应"""
    id: int
    assessment_id: int
    overall_score: Optional[float]
    risk_level: Optional[RiskLevel]
    assessment_result: Optional[str]
    created_at: datetime
    updated_at: datetime


class DataProcessingActivityAssessmentBase(BaseSchema):
    """数据处理活动安全评估基础模式"""
    collection_legality: Optional[Dict[str, Any]] = None
    third_party_source_verification: Optional[Dict[str, Any]] = None
    data_quality_analysis: Optional[Dict[str, Any]] = None
    storage_location_compliance: Optional[Dict[str, Any]] = None
    logical_storage_security: Optional[Dict[str, Any]] = None
    storage_medium_security: Optional[Dict[str, Any]] = None
    transmission_encryption: Optional[Dict[str, Any]] = None
    transmission_protocol_security: Optional[Dict[str, Any]] = None
    usage_behavior_analysis: Optional[Dict[str, Any]] = None
    processing_environment_security: Optional[Dict[str, Any]] = None
    provision_legality: Optional[Dict[str, Any]] = None
    recipient_security_assessment: Optional[Dict[str, Any]] = None
    cross_border_risk_assessment: Optional[Dict[str, Any]] = None
    disclosure_review: Optional[Dict[str, Any]] = None
    deletion_policy_compliance: Optional[Dict[str, Any]] = None
    storage_medium_destruction: Optional[Dict[str, Any]] = None


class DataProcessingActivityAssessmentCreate(DataProcessingActivityAssessmentBase):
    """创建数据处理活动安全评估"""
    assessment_id: int


class DataProcessingActivityAssessmentResponse(DataProcessingActivityAssessmentBase):
    """数据处理活动安全评估响应"""
    id: int
    assessment_id: int
    overall_score: Optional[float]
    risk_level: Optional[RiskLevel]
    assessment_result: Optional[str]
    created_at: datetime
    updated_at: datetime


class DataSecurityTechnologyAssessmentBase(BaseSchema):
    """数据安全技术评估基础模式"""
    network_resource_status: Optional[Dict[str, Any]] = None
    network_isolation_effectiveness: Optional[Dict[str, Any]] = None
    boundary_protection_policy: Optional[Dict[str, Any]] = None
    authentication_strength: Optional[Dict[str, Any]] = None
    permission_allocation_analysis: Optional[Dict[str, Any]] = None
    privileged_account_monitoring: Optional[Dict[str, Any]] = None
    anomaly_detection_rules: Optional[Dict[str, Any]] = None
    threat_intelligence: Optional[Dict[str, Any]] = None
    data_masking_policy_compliance: Optional[Dict[str, Any]] = None
    masking_effectiveness_verification: Optional[Dict[str, Any]] = None
    dlp_policy_config: Optional[Dict[str, Any]] = None
    sensitive_data_flow_analysis: Optional[Dict[str, Any]] = None
    api_security_config: Optional[Dict[str, Any]] = None
    interface_access_control: Optional[Dict[str, Any]] = None
    backup_policy_compliance: Optional[Dict[str, Any]] = None
    recovery_test_records: Optional[Dict[str, Any]] = None
    audit_log_integrity: Optional[Dict[str, Any]] = None
    anomaly_auto_marking: Optional[Dict[str, Any]] = None


class DataSecurityTechnologyAssessmentCreate(DataSecurityTechnologyAssessmentBase):
    """创建数据安全技术评估"""
    assessment_id: int


class DataSecurityTechnologyAssessmentResponse(DataSecurityTechnologyAssessmentBase):
    """数据安全技术评估响应"""
    id: int
    assessment_id: int
    overall_score: Optional[float]
    risk_level: Optional[RiskLevel]
    assessment_result: Optional[str]
    created_at: datetime
    updated_at: datetime


class PersonalInfoProtectionAssessmentBase(BaseSchema):
    """个人信息保护评估基础模式"""
    basic_principles_compliance: Optional[Dict[str, Any]] = None
    notification_consent_mechanism: Optional[Dict[str, Any]] = None
    sensitive_info_special_protection: Optional[Dict[str, Any]] = None
    subject_rights_guarantee: Optional[Dict[str, Any]] = None
    security_incident_response: Optional[Dict[str, Any]] = None
    gbt39335_compliance: Optional[Dict[str, Any]] = None


class PersonalInfoProtectionAssessmentCreate(PersonalInfoProtectionAssessmentBase):
    """创建个人信息保护评估"""
    assessment_id: int


class PersonalInfoProtectionAssessmentResponse(PersonalInfoProtectionAssessmentBase):
    """个人信息保护评估响应"""
    id: int
    assessment_id: int
    overall_score: Optional[float]
    risk_level: Optional[RiskLevel]
    assessment_result: Optional[str]
    created_at: datetime
    updated_at: datetime


class RiskItemBase(BaseSchema):
    """风险评估项基础模式"""
    category: str  # 改为字符串类型，避免枚举序列化问题
    sub_category: Optional[str] = None
    item_name: str
    item_code: Optional[str] = None
    description: Optional[str] = None
    assessment_result: Optional[str] = None
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None  # 改为字符串类型，避免枚举序列化问题
    possibility: Optional[float] = None
    impact: Optional[float] = None
    evidence: Optional[Dict[str, Any]] = None


class RiskItemCreate(RiskItemBase):
    """创建风险评估项"""
    assessment_id: int
    assessor_id: Optional[int] = None


class RiskItemResponse(RiskItemBase):
    """风险评估项响应"""
    id: int
    assessment_id: int
    assessor_id: Optional[int]
    assessed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

