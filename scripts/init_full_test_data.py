#!/usr/bin/env python3
"""
初始化完整测试数据脚本 - 包含评估、风险、资产、报告等完整数据
"""
import asyncio
import sys
import os
from datetime import datetime, timedelta
import random

# 添加共享模块路径
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'shared'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'backend', 'assessment-prep'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'backend', 'risk-assessment'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'backend', 'tech-detection'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'backend', 'risk-analysis'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'backend', 'risk-disposal'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'backend', 'report'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError
from common.config import settings
from common.models import User, Organization
from common.utils import get_password_hash

# 导入各模块模型 - 使用 importlib 导入带连字符的目录
import importlib.util

# 导入 assessment-prep 模块
spec = importlib.util.spec_from_file_location(
    "assessment_prep_models",
    os.path.join(PROJECT_ROOT, "backend", "assessment-prep", "models.py")
)
assessment_prep_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assessment_prep_models)
AssessmentTarget = assessment_prep_models.AssessmentTarget
Assessment = assessment_prep_models.Assessment
AssessmentScope = assessment_prep_models.AssessmentScope
AssessmentTeam = assessment_prep_models.AssessmentTeam
AssessmentPlan = assessment_prep_models.AssessmentPlan
AssessmentStatus = assessment_prep_models.AssessmentStatus

# 导入 risk-assessment 模块
spec = importlib.util.spec_from_file_location(
    "risk_assessment_models",
    os.path.join(PROJECT_ROOT, "backend", "risk-assessment", "models.py")
)
risk_assessment_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(risk_assessment_models)
RiskItem = risk_assessment_models.RiskItem
SecurityManagementAssessment = risk_assessment_models.SecurityManagementAssessment
DataProcessingActivityAssessment = risk_assessment_models.DataProcessingActivityAssessment
RiskLevel = risk_assessment_models.RiskLevel
AssessmentCategory = risk_assessment_models.AssessmentCategory

# 导入 tech-detection 模块
spec = importlib.util.spec_from_file_location(
    "tech_detection_models",
    os.path.join(PROJECT_ROOT, "backend", "tech-detection", "models.py")
)
tech_detection_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tech_detection_models)
DataAsset = tech_detection_models.DataAsset
AssetType = tech_detection_models.AssetType
ScanStatus = tech_detection_models.ScanStatus

# 导入 risk-analysis 模块
spec = importlib.util.spec_from_file_location(
    "risk_analysis_models",
    os.path.join(PROJECT_ROOT, "backend", "risk-analysis", "models.py")
)
risk_analysis_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(risk_analysis_models)
RiskAnalysis = risk_analysis_models.RiskAnalysis
RiskItemAnalysis = risk_analysis_models.RiskItemAnalysis
RiskTrendAnalysis = risk_analysis_models.RiskTrendAnalysis
ComplianceGapAnalysis = risk_analysis_models.ComplianceGapAnalysis

# 导入 risk-disposal 模块
spec = importlib.util.spec_from_file_location(
    "risk_disposal_models",
    os.path.join(PROJECT_ROOT, "backend", "risk-disposal", "models.py")
)
risk_disposal_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(risk_disposal_models)
DisposalSuggestion = risk_disposal_models.DisposalSuggestion
DisposalTask = risk_disposal_models.DisposalTask
DisposalStatus = risk_disposal_models.DisposalStatus
TaskStatus = risk_disposal_models.TaskStatus

# 导入 report 模块
spec = importlib.util.spec_from_file_location(
    "report_models",
    os.path.join(PROJECT_ROOT, "backend", "report", "models.py")
)
report_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report_models)
ReportTemplate = report_models.ReportTemplate
Report = report_models.Report
ReportType = report_models.ReportType
ReportStatus = report_models.ReportStatus

# 创建数据库连接
engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def check_database():
    """检查数据库连接和表是否存在"""
    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
            print("✓ 数据库连接成功")
            
            # 检查关键表是否存在
            result = await session.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'assessment_targets'
                );
            """))
            table_exists = result.scalar()
            
            if not table_exists:
                print("⚠ 数据库表不存在，正在创建所有表...")
                # 注意：所有模型已经在文件顶部通过 importlib 导入了
                # 它们应该已经注册到 Base.metadata 中了
                # 直接创建表即可
                from common.database import Base, init_db
                print(f"  已注册的表数量: {len(Base.metadata.tables)}")
                if len(Base.metadata.tables) == 0:
                    print("  ⚠ 警告：没有检测到已注册的表，可能需要检查模型导入")
                await init_db()
                print("✓ 数据库表创建完成")
            else:
                print("✓ 数据库表已存在")
            
            return True
    except OperationalError as e:
        error_msg = str(e)
        print(f"\n✗ 数据库连接失败: {error_msg}\n")
        print("请先运行: make init-db-user")
        return False
    except Exception as e:
        print(f"\n✗ 错误: {e}\n")
        import traceback
        traceback.print_exc()
        return False


async def init_full_test_data():
    """初始化完整测试数据"""
    async with AsyncSessionLocal() as session:
        try:
            # 1. 获取或创建组织和用户
            print("=" * 60)
            print("1. 准备基础数据（组织、用户）")
            print("=" * 60)
            
            org_result = await session.execute(select(Organization).where(Organization.name == "测试组织"))
            org = org_result.scalar_one_or_none()
            
            if not org:
                org = Organization(
                    name="测试组织",
                    code="TEST_ORG_001",
                    description="用于测试的组织",
                    address="北京市朝阳区测试路123号",
                    contact_person="测试联系人",
                    contact_phone="13800138000",
                    status="active"
                )
                session.add(org)
                await session.flush()
                print(f"✓ 创建组织: {org.name}")
            else:
                print(f"✓ 组织已存在: {org.name}")
            
            # 获取用户
            users_result = await session.execute(select(User).where(User.is_deleted == False))
            users = users_result.scalars().all()
            
            if not users:
                print("⚠ 未找到用户，请先运行: make init-test-data")
                return
            
            admin_user = next((u for u in users if u.role == "admin"), users[0])
            regular_users = [u for u in users if u.role == "user"]
            
            print(f"✓ 找到 {len(users)} 个用户")
            await session.flush()
            
            # 2. 创建评估目标
            print("\n" + "=" * 60)
            print("2. 创建评估目标")
            print("=" * 60)
            
            targets_data = [
                {
                    "name": "2025年度数据安全风险评估",
                    "description": "全面评估组织数据安全风险，识别潜在威胁和漏洞",
                    "data_types": ["个人信息", "重要数据", "核心数据", "一般数据"],
                    "data_scale": "TB级（约500TB）",
                    "data_distribution": "分布式存储，包括本地数据中心和云存储",
                    "processing_activities": [
                        {"type": "收集", "description": "收集用户个人信息和业务数据"},
                        {"type": "存储", "description": "存储在关系型数据库和NoSQL数据库"},
                        {"type": "使用", "description": "用于业务分析和用户画像"},
                        {"type": "传输", "description": "通过API和消息队列传输数据"},
                        {"type": "删除", "description": "定期清理过期数据"}
                    ]
                },
                {
                    "name": "个人信息保护专项评估",
                    "description": "针对个人信息保护合规性进行专项评估",
                    "data_types": ["个人信息", "敏感个人信息"],
                    "data_scale": "GB级（约50GB）",
                    "data_distribution": "集中存储在加密数据库中",
                    "processing_activities": [
                        {"type": "收集", "description": "收集用户注册和交易信息"},
                        {"type": "存储", "description": "加密存储个人信息"},
                        {"type": "使用", "description": "用于用户服务和营销"},
                        {"type": "提供", "description": "向第三方合作伙伴提供脱敏数据"}
                    ]
                },
                {
                    "name": "核心数据资产安全评估",
                    "description": "评估核心业务数据的安全保护措施",
                    "data_types": ["核心数据", "重要数据"],
                    "data_scale": "TB级（约200TB）",
                    "data_distribution": "主从数据库架构，异地备份",
                    "processing_activities": [
                        {"type": "存储", "description": "主从数据库存储"},
                        {"type": "备份", "description": "每日增量备份，每周全量备份"},
                        {"type": "恢复", "description": "定期进行灾难恢复演练"}
                    ]
                }
            ]
            
            targets = []
            for target_data in targets_data:
                result = await session.execute(select(AssessmentTarget).where(AssessmentTarget.name == target_data["name"]))
                target = result.scalar_one_or_none()
                
                if not target:
                    target = AssessmentTarget(
                        name=target_data["name"],
                        description=target_data["description"],
                        data_types=target_data["data_types"],
                        data_scale=target_data["data_scale"],
                        data_distribution=target_data["data_distribution"],
                        processing_activities=target_data["processing_activities"],
                        organization_id=org.id,
                        created_by=admin_user.username
                    )
                    session.add(target)
                    await session.flush()
                    print(f"✓ 创建评估目标: {target.name}")
                else:
                    print(f"✓ 评估目标已存在: {target.name}")
                targets.append(target)
            
            # 3. 创建评估项目
            print("\n" + "=" * 60)
            print("3. 创建评估项目")
            print("=" * 60)
            
            assessments_data = [
                {
                    "name": "2025年度数据安全风险评估",
                    "code": "ASSESS-2025-001",
                    "target": targets[0],
                    "status": AssessmentStatus.IN_PROGRESS,
                    "start_date": datetime.now() - timedelta(days=30),
                    "end_date": datetime.now() + timedelta(days=60),
                    "description": "全面评估组织数据安全风险",
                    "leader": admin_user
                },
                {
                    "name": "个人信息保护专项评估",
                    "code": "ASSESS-2025-002",
                    "target": targets[1],
                    "status": AssessmentStatus.COMPLETED,
                    "start_date": datetime.now() - timedelta(days=90),
                    "end_date": datetime.now() - timedelta(days=10),
                    "description": "个人信息保护合规性评估",
                    "leader": regular_users[0] if regular_users else admin_user
                },
                {
                    "name": "核心数据资产安全评估",
                    "code": "ASSESS-2025-003",
                    "target": targets[2],
                    "status": AssessmentStatus.PREPARING,
                    "start_date": datetime.now() + timedelta(days=7),
                    "end_date": datetime.now() + timedelta(days=90),
                    "description": "核心数据资产安全评估",
                    "leader": regular_users[1] if len(regular_users) > 1 else admin_user
                }
            ]
            
            assessments = []
            for assess_data in assessments_data:
                result = await session.execute(select(Assessment).where(Assessment.code == assess_data["code"]))
                assessment = result.scalar_one_or_none()
                
                if not assessment:
                    assessment = Assessment(
                        name=assess_data["name"],
                        code=assess_data["code"],
                        target_id=assess_data["target"].id,
                        status=assess_data["status"],
                        start_date=assess_data["start_date"],
                        end_date=assess_data["end_date"],
                        description=assess_data["description"],
                        leader_id=assess_data["leader"].id,
                        created_by=admin_user.username
                    )
                    session.add(assessment)
                    await session.flush()
                    print(f"✓ 创建评估: {assessment.name} ({assessment.code}) - 状态: {assess_data['status'].value}")
                else:
                    # 如果评估已存在，确保状态正确（特别是 COMPLETED 状态的评估）
                    if assess_data["status"] == AssessmentStatus.COMPLETED and assessment.status != AssessmentStatus.COMPLETED:
                        assessment.status = AssessmentStatus.COMPLETED
                        print(f"✓ 更新评估状态: {assessment.name} -> COMPLETED")
                    print(f"✓ 评估已存在: {assessment.name} - 状态: {assessment.status.value}")
                assessments.append(assessment)
            
            # 4. 创建评估范围
            print("\n" + "=" * 60)
            print("4. 创建评估范围")
            print("=" * 60)
            
            for assessment in assessments:
                result = await session.execute(select(AssessmentScope).where(AssessmentScope.assessment_id == assessment.id))
                scope = result.scalar_one_or_none()
                
                if not scope:
                    scope = AssessmentScope(
                        assessment_id=assessment.id,
                        scope_type="comprehensive",
                        scope_config={
                            "departments": ["IT部门", "安全部门", "业务部门", "合规部门"],
                            "systems": ["核心业务系统", "数据平台", "用户系统", "支付系统"],
                            "data_categories": ["个人信息", "重要数据", "核心数据"],
                            "geographic_scope": ["北京", "上海", "深圳"]
                        },
                        boundary_visualization="评估范围包括所有业务系统和数据资产",
                        created_by=admin_user.username
                    )
                    session.add(scope)
                    print(f"✓ 创建评估范围: {assessment.name}")
            
            # 5. 创建评估团队
            print("\n" + "=" * 60)
            print("5. 创建评估团队")
            print("=" * 60)
            
            for i, assessment in enumerate(assessments):
                # 为每个评估创建团队
                team_roles = [
                    ("leader", assessment.leader_id),
                ]
                
                # 添加成员
                for j, user in enumerate(regular_users[:3]):
                    team_roles.append(("member", user.id))
                
                for role, user_id in team_roles:
                    result = await session.execute(
                        select(AssessmentTeam).where(
                            AssessmentTeam.assessment_id == assessment.id,
                            AssessmentTeam.user_id == user_id
                        )
                    )
                    team_member = result.scalar_one_or_none()
                    
                    if not team_member:
                        team_member = AssessmentTeam(
                            assessment_id=assessment.id,
                            user_id=user_id,
                            role=role,
                            is_third_party=False,
                            nda_signed=True,
                            nda_signed_at=datetime.now() - timedelta(days=5),
                            created_by=admin_user.username
                        )
                        session.add(team_member)
                
                print(f"✓ 创建评估团队: {assessment.name} ({len(team_roles)} 人)")
            
            # 6. 创建评估方案
            print("\n" + "=" * 60)
            print("6. 创建评估方案")
            print("=" * 60)
            
            for assessment in assessments:
                result = await session.execute(select(AssessmentPlan).where(AssessmentPlan.assessment_id == assessment.id))
                plan = result.scalar_one_or_none()
                
                if not plan:
                    plan = AssessmentPlan(
                        assessment_id=assessment.id,
                        plan_name=f"{assessment.name}评估方案",
                        content=f"""
## 评估目标
{assessment.description}

## 评估范围
- 数据安全管理体系
- 数据处理活动安全
- 数据安全技术措施
- 个人信息保护

## 评估方法
1. 文档审查
2. 现场访谈
3. 技术检测
4. 专家评议

## 评估计划
- 第一阶段：准备阶段（1周）
- 第二阶段：实施阶段（4周）
- 第三阶段：报告阶段（1周）
                        """,
                        basis="GB/T 45577-2025 数据安全风险评估方法",
                        methods="采用定性与定量相结合的方法",
                        test_plan={
                            "penetration_testing": True,
                            "code_review": True,
                            "configuration_audit": True
                        },
                        approval_status="approved",
                        approved_by=admin_user.id,
                        approved_at=datetime.now() - timedelta(days=10),
                        created_by=admin_user.username
                    )
                    session.add(plan)
                    print(f"✓ 创建评估方案: {assessment.name}")
            
            await session.flush()
            
            # 7. 创建风险评估项
            print("\n" + "=" * 60)
            print("7. 创建风险评估项")
            print("=" * 60)
            
            risk_items_data = [
                # 数据安全管理评估项
                {"category": AssessmentCategory.DATA_SECURITY_MANAGEMENT, "sub_category": "安全管理制度", "item_name": "数据安全管理制度完整性", "risk_score": 0.75, "risk_level": RiskLevel.HIGH},
                {"category": AssessmentCategory.DATA_SECURITY_MANAGEMENT, "sub_category": "安全组织机构", "item_name": "数据安全组织架构", "risk_score": 0.65, "risk_level": RiskLevel.MEDIUM},
                {"category": AssessmentCategory.DATA_SECURITY_MANAGEMENT, "sub_category": "分类分级管理", "item_name": "数据分类分级标识", "risk_score": 0.55, "risk_level": RiskLevel.MEDIUM},
                {"category": AssessmentCategory.DATA_SECURITY_MANAGEMENT, "sub_category": "人员安全管理", "item_name": "人员背景调查", "risk_score": 0.45, "risk_level": RiskLevel.LOW},
                
                # 数据处理活动安全评估项
                {"category": AssessmentCategory.DATA_PROCESSING_ACTIVITY, "sub_category": "数据收集安全", "item_name": "数据收集合法性", "risk_score": 0.70, "risk_level": RiskLevel.HIGH},
                {"category": AssessmentCategory.DATA_PROCESSING_ACTIVITY, "sub_category": "数据存储安全", "item_name": "数据加密存储", "risk_score": 0.60, "risk_level": RiskLevel.MEDIUM},
                {"category": AssessmentCategory.DATA_PROCESSING_ACTIVITY, "sub_category": "数据传输安全", "item_name": "数据传输加密", "risk_score": 0.50, "risk_level": RiskLevel.MEDIUM},
                {"category": AssessmentCategory.DATA_PROCESSING_ACTIVITY, "sub_category": "数据使用安全", "item_name": "数据访问控制", "risk_score": 0.80, "risk_level": RiskLevel.VERY_HIGH},
                
                # 数据安全技术评估项
                {"category": AssessmentCategory.DATA_SECURITY_TECHNOLOGY, "sub_category": "身份认证", "item_name": "多因素身份认证", "risk_score": 0.65, "risk_level": RiskLevel.MEDIUM},
                {"category": AssessmentCategory.DATA_SECURITY_TECHNOLOGY, "sub_category": "访问控制", "item_name": "细粒度访问控制", "risk_score": 0.75, "risk_level": RiskLevel.HIGH},
                {"category": AssessmentCategory.DATA_SECURITY_TECHNOLOGY, "sub_category": "数据加密", "item_name": "数据加密算法强度", "risk_score": 0.55, "risk_level": RiskLevel.MEDIUM},
                {"category": AssessmentCategory.DATA_SECURITY_TECHNOLOGY, "sub_category": "安全审计", "item_name": "数据访问审计日志", "risk_score": 0.70, "risk_level": RiskLevel.HIGH},
                
                # 个人信息保护评估项
                {"category": AssessmentCategory.PERSONAL_INFO_PROTECTION, "sub_category": "告知同意", "item_name": "隐私政策告知", "risk_score": 0.60, "risk_level": RiskLevel.MEDIUM},
                {"category": AssessmentCategory.PERSONAL_INFO_PROTECTION, "sub_category": "最小必要", "item_name": "个人信息收集最小化", "risk_score": 0.65, "risk_level": RiskLevel.MEDIUM},
                {"category": AssessmentCategory.PERSONAL_INFO_PROTECTION, "sub_category": "用户权利", "item_name": "用户权利保障机制", "risk_score": 0.50, "risk_level": RiskLevel.MEDIUM},
            ]
            
            for assessment in assessments[:2]:  # 为前两个评估创建风险项
                for idx, item_data in enumerate(risk_items_data, start=1):
                    result = await session.execute(
                        select(RiskItem).where(
                            RiskItem.assessment_id == assessment.id,
                            RiskItem.item_name == item_data["item_name"]
                        )
                    )
                    risk_item = result.scalar_one_or_none()
                    
                    if not risk_item:
                        risk_item = RiskItem(
                            assessment_id=assessment.id,
                            category=item_data["category"],
                            sub_category=item_data["sub_category"],
                            item_name=item_data["item_name"],
                            item_code=f"RISK-{assessment.id}-{idx:03d}",
                            description=f"{item_data['item_name']}的详细评估",
                            assessment_result=f"评估结果：风险等级为{item_data['risk_level'].value}",
                            risk_score=item_data["risk_score"],
                            risk_level=item_data["risk_level"],
                            possibility=random.uniform(0.3, 0.9),
                            impact=random.uniform(0.4, 0.9),
                            evidence={"documents": ["评估报告.pdf", "检测结果.xlsx"]},
                            assessor_id=random.choice(regular_users).id if regular_users else admin_user.id,
                            assessed_at=datetime.now() - timedelta(days=random.randint(1, 20)),
                            created_by=admin_user.username
                        )
                        session.add(risk_item)
                
                print(f"✓ 为评估 {assessment.name} 创建 {len(risk_items_data)} 个风险项")
            
            await session.flush()
            
            # 8. 创建数据资产
            print("\n" + "=" * 60)
            print("8. 创建数据资产")
            print("=" * 60)
            
            assets_data = [
                {"name": "核心业务数据库", "type": AssetType.DATABASE, "ip": "192.168.1.100", "port": 5432, "classification": "核心数据"},
                {"name": "用户信息数据库", "type": AssetType.DATABASE, "ip": "192.168.1.101", "port": 3306, "classification": "重要数据"},
                {"name": "大数据分析平台", "type": AssetType.BIG_DATA_PLATFORM, "ip": "192.168.1.200", "port": 8080, "classification": "重要数据"},
                {"name": "对象存储服务", "type": AssetType.CLOUD_STORAGE, "ip": "10.0.0.50", "port": 9000, "classification": "一般数据"},
                {"name": "办公终端集群", "type": AssetType.OFFICE_TERMINAL, "ip": "192.168.2.0/24", "port": None, "classification": "一般数据"},
            ]
            
            for idx, asset_data in enumerate(assets_data, start=1):
                result = await session.execute(select(DataAsset).where(DataAsset.asset_name == asset_data["name"]))
                asset = result.scalar_one_or_none()
                
                if not asset:
                    asset = DataAsset(
                        asset_name=asset_data["name"],
                        asset_type=asset_data["type"],
                        asset_code=f"ASSET-{idx:03d}",
                        ip_address=asset_data["ip"],
                        port=asset_data["port"],
                        description=f"{asset_data['name']}的详细描述",
                        classification=asset_data["classification"],
                        sensitivity_level="高" if asset_data["classification"] in ["核心数据", "重要数据"] else "中",
                        owner=random.choice(regular_users).full_name if regular_users else "系统管理员",
                        organization_id=org.id,
                        meta_data={"environment": "生产环境", "backup": "已备份"},
                        created_by=admin_user.username
                    )
                    session.add(asset)
                    print(f"✓ 创建数据资产: {asset.asset_name}")
            
            await session.flush()
            
            # 9. 创建风险分析
            print("\n" + "=" * 60)
            print("9. 创建风险分析")
            print("=" * 60)
            
            analyses = []
            # 为所有评估创建风险分析
            for assessment in assessments:
                result = await session.execute(
                    select(RiskAnalysis).where(RiskAnalysis.assessment_id == assessment.id)
                )
                analysis = result.scalar_one_or_none()
                
                if not analysis:
                    # 获取该评估的风险项
                    risk_items_result = await session.execute(
                        select(RiskItem).where(
                            RiskItem.assessment_id == assessment.id,
                            RiskItem.is_deleted == False
                        )
                    )
                    assessment_risk_items = risk_items_result.scalars().all()
                    
                    if assessment_risk_items:
                        # 计算总体风险评分
                        total_score = sum([r.risk_score for r in assessment_risk_items])
                        overall_score = total_score / len(assessment_risk_items) if assessment_risk_items else 0
                        
                        # 统计各等级风险数量
                        very_high_count = len([r for r in assessment_risk_items if r.risk_level == RiskLevel.VERY_HIGH])
                        high_count = len([r for r in assessment_risk_items if r.risk_level == RiskLevel.HIGH])
                        medium_count = len([r for r in assessment_risk_items if r.risk_level == RiskLevel.MEDIUM])
                        low_count = len([r for r in assessment_risk_items if r.risk_level == RiskLevel.LOW])
                        
                        # 确定总体风险等级
                        if overall_score >= 0.8 or very_high_count > 0:
                            risk_level = RiskLevel.VERY_HIGH
                        elif overall_score >= 0.6 or high_count >= 5:
                            risk_level = RiskLevel.HIGH
                        elif overall_score >= 0.4:
                            risk_level = RiskLevel.MEDIUM
                        else:
                            risk_level = RiskLevel.LOW
                        
                        analysis = RiskAnalysis(
                            assessment_id=assessment.id,
                            analysis_name=f"{assessment.name}风险分析",
                            analysis_type="comprehensive",
                            risk_matrix_config={
                                "possibility_levels": 5,
                                "impact_levels": 5,
                                "matrix": [
                                    [
                                        {"level": "very_high", "color": "#cf1322", "description": "极高风险：可能性5，影响程度5"},
                                        {"level": "very_high", "color": "#cf1322", "description": "极高风险：可能性5，影响程度4"},
                                        {"level": "high", "color": "#ff4d4f", "description": "高风险：可能性5，影响程度3"},
                                        {"level": "high", "color": "#ff4d4f", "description": "高风险：可能性5，影响程度2"},
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性5，影响程度1"}
                                    ],
                                    [
                                        {"level": "very_high", "color": "#cf1322", "description": "极高风险：可能性4，影响程度5"},
                                        {"level": "high", "color": "#ff4d4f", "description": "高风险：可能性4，影响程度4"},
                                        {"level": "high", "color": "#ff4d4f", "description": "高风险：可能性4，影响程度3"},
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性4，影响程度2"},
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性4，影响程度1"}
                                    ],
                                    [
                                        {"level": "high", "color": "#ff4d4f", "description": "高风险：可能性3，影响程度5"},
                                        {"level": "high", "color": "#ff4d4f", "description": "高风险：可能性3，影响程度4"},
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性3，影响程度3"},
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性3，影响程度2"},
                                        {"level": "low", "color": "#52c41a", "description": "低风险：可能性3，影响程度1"}
                                    ],
                                    [
                                        {"level": "high", "color": "#ff4d4f", "description": "高风险：可能性2，影响程度5"},
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性2，影响程度4"},
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性2，影响程度3"},
                                        {"level": "low", "color": "#52c41a", "description": "低风险：可能性2，影响程度2"},
                                        {"level": "low", "color": "#52c41a", "description": "低风险：可能性2，影响程度1"}
                                    ],
                                    [
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性1，影响程度5"},
                                        {"level": "medium", "color": "#faad14", "description": "中风险：可能性1，影响程度4"},
                                        {"level": "low", "color": "#52c41a", "description": "低风险：可能性1，影响程度3"},
                                        {"level": "low", "color": "#52c41a", "description": "低风险：可能性1，影响程度2"},
                                        {"level": "very_low", "color": "#73d13d", "description": "极低风险：可能性1，影响程度1"}
                                    ],
                                ],
                                "legend": {
                                    "very_high": {"label": "极高风险", "color": "#cf1322", "threshold": 0.8},
                                    "high": {"label": "高风险", "color": "#ff4d4f", "threshold": 0.6},
                                    "medium": {"label": "中风险", "color": "#faad14", "threshold": 0.4},
                                    "low": {"label": "低风险", "color": "#52c41a", "threshold": 0.2},
                                    "very_low": {"label": "极低风险", "color": "#73d13d", "threshold": 0.0}
                                }
                            },
                            risk_thresholds={
                                "very_high": 0.8,
                                "high": 0.6,
                                "medium": 0.4,
                                "low": 0.2
                            },
                            overall_risk_score=overall_score,
                            overall_risk_level=risk_level,
                            risk_summary=f"总体风险评分：{overall_score:.2%}，风险等级：{risk_level.value}。共识别{len(assessment_risk_items)}个风险项，其中极高风险{very_high_count}个，高风险{high_count}个，中风险{medium_count}个，低风险{low_count}个。",
                            analysis_result={
                                "very_high_risk_count": very_high_count,
                                "high_risk_count": high_count,
                                "medium_risk_count": medium_count,
                                "low_risk_count": low_count,
                                "total_risks": len(assessment_risk_items),
                                "risk_distribution": {
                                    "very_high": very_high_count,
                                    "high": high_count,
                                    "medium": medium_count,
                                    "low": low_count
                                },
                                "risk_trend": [
                                    {"date": (datetime.now() - timedelta(days=150)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.20))},
                                    {"date": (datetime.now() - timedelta(days=120)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.18))},
                                    {"date": (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.15))},
                                    {"date": (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.12))},
                                    {"date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.08))},
                                    {"date": (datetime.now() - timedelta(days=20)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.05))},
                                    {"date": (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.02))},
                                    {"date": datetime.now().strftime("%Y-%m-%d"), "score": overall_score}
                                ],
                                "category_distribution": {
                                    "数据安全管理": len([r for r in assessment_risk_items if "管理" in str(r.category) or "管理" in str(r.sub_category)]),
                                    "数据处理活动": len([r for r in assessment_risk_items if "处理" in str(r.category) or "处理" in str(r.sub_category)]),
                                    "数据安全技术": len([r for r in assessment_risk_items if "技术" in str(r.category) or "技术" in str(r.sub_category)]),
                                    "个人信息保护": len([r for r in assessment_risk_items if "信息" in str(r.category) or "信息" in str(r.sub_category)])
                                },
                                "top_risks": [
                                    {
                                        "item_name": r.item_name,
                                        "risk_score": r.risk_score,
                                        "risk_level": r.risk_level.value if hasattr(r.risk_level, 'value') else str(r.risk_level),
                                        "category": r.category.value if hasattr(r.category, 'value') else str(r.category)
                                    }
                                    for r in sorted(assessment_risk_items, key=lambda x: x.risk_score, reverse=True)[:10]
                                ]
                            },
                            analyzed_at=datetime.now() - timedelta(days=5),
                            created_by=admin_user.username
                        )
                        session.add(analysis)
                        await session.flush()
                        
                        # 为每个风险项创建风险项分析
                        for risk_item in assessment_risk_items:
                            item_analysis_result = await session.execute(
                                select(RiskItemAnalysis).where(
                                    RiskItemAnalysis.analysis_id == analysis.id,
                                    RiskItemAnalysis.risk_item_id == risk_item.id
                                )
                            )
                            item_analysis = item_analysis_result.scalar_one_or_none()
                            
                            if not item_analysis:
                                item_analysis = RiskItemAnalysis(
                                    analysis_id=analysis.id,
                                    risk_item_id=risk_item.id,
                                    possibility=risk_item.possibility,
                                    impact=risk_item.impact,
                                    risk_score=risk_item.risk_score,
                                    risk_level=risk_item.risk_level,
                                    risk_description=f"{risk_item.item_name}的风险分析：可能性{risk_item.possibility:.2%}，影响程度{risk_item.impact:.2%}，综合风险评分{risk_item.risk_score:.2%}。",
                                    contributing_factors={
                                        "technical": ["技术防护不足", "系统漏洞"],
                                        "management": ["管理制度不完善", "人员培训不足"],
                                        "operational": ["操作流程不规范", "监控不足"]
                                    },
                                    created_by=admin_user.username
                                )
                                session.add(item_analysis)
                        
                        print(f"✓ 创建风险分析: {assessment.name} (包含 {len(assessment_risk_items)} 个风险项分析)")
                        analyses.append(analysis)
            
            await session.flush()
            
            # 9.1 创建风险趋势分析
            print("\n" + "=" * 60)
            print("9.1 创建风险趋势分析")
            print("=" * 60)
            
            for assessment in assessments[:2]:
                # 创建月度趋势分析
                trend_result = await session.execute(
                    select(RiskTrendAnalysis).where(
                        RiskTrendAnalysis.assessment_id == assessment.id,
                        RiskTrendAnalysis.trend_type == "monthly"
                    )
                )
                trend = trend_result.scalar_one_or_none()
                
                if not trend:
                    # 生成6个月的趋势数据
                    trend_data = []
                    base_score = random.uniform(0.5, 0.8)
                    for i in range(6):
                        date = datetime.now() - timedelta(days=30 * (6 - i))
                        # 模拟风险评分的变化趋势
                        score = base_score + random.uniform(-0.1, 0.1) + (i * 0.02)
                        score = max(0, min(1, score))
                        trend_data.append({
                            "date": date.strftime("%Y-%m-%d"),
                            "score": score,
                            "risk_count": random.randint(10, 20),
                            "high_risk_count": random.randint(2, 8)
                        })
                    
                    trend = RiskTrendAnalysis(
                        assessment_id=assessment.id,
                        trend_type="monthly",
                        time_period="6个月",
                        trend_data=trend_data,
                        trend_description="过去6个月的风险评分变化趋势，显示风险整体呈上升趋势，需要加强风险管控措施。",
                        risk_evolution_path={
                            "initial": {"score": trend_data[0]["score"], "date": trend_data[0]["date"]},
                            "current": {"score": trend_data[-1]["score"], "date": trend_data[-1]["date"]},
                            "trend": "上升" if trend_data[-1]["score"] > trend_data[0]["score"] else "下降",
                            "change_rate": abs(trend_data[-1]["score"] - trend_data[0]["score"]) / trend_data[0]["score"] * 100 if trend_data[0]["score"] > 0 else 0
                        },
                        analyzed_at=datetime.now() - timedelta(days=1),
                        created_by=admin_user.username
                    )
                    session.add(trend)
                    print(f"✓ 创建风险趋势分析: {assessment.name} (6个月趋势)")
            
            await session.flush()
            
            # 9.2 创建合规差距分析
            print("\n" + "=" * 60)
            print("9.2 创建合规差距分析")
            print("=" * 60)
            
            standards = [
                {"name": "GB/T 45577-2025", "version": "2025", "compliance_rate": 0.65},
                {"name": "个人信息保护法", "version": "2021", "compliance_rate": 0.72},
                {"name": "数据安全法", "version": "2021", "compliance_rate": 0.68},
            ]
            
            for assessment in assessments[:2]:
                for standard_info in standards:
                    gap_result = await session.execute(
                        select(ComplianceGapAnalysis).where(
                            ComplianceGapAnalysis.assessment_id == assessment.id,
                            ComplianceGapAnalysis.standard_name == standard_info["name"]
                        )
                    )
                    gap = gap_result.scalar_one_or_none()
                    
                    if not gap:
                        gap_items = [
                            {
                                "item": "数据分类分级管理制度",
                                "requirement": "建立数据分类分级管理制度",
                                "current_status": "部分实施",
                                "gap_level": "medium",
                                "improvement_priority": "high"
                            },
                            {
                                "item": "数据安全事件应急预案",
                                "requirement": "制定数据安全事件应急预案",
                                "current_status": "未制定",
                                "gap_level": "high",
                                "improvement_priority": "high"
                            },
                            {
                                "item": "数据安全培训",
                                "requirement": "定期开展数据安全培训",
                                "current_status": "已开展",
                                "gap_level": "low",
                                "improvement_priority": "medium"
                            },
                            {
                                "item": "数据访问权限控制",
                                "requirement": "实施细粒度访问控制",
                                "current_status": "部分实施",
                                "gap_level": "medium",
                                "improvement_priority": "high"
                            },
                            {
                                "item": "数据加密存储",
                                "requirement": "对敏感数据进行加密存储",
                                "current_status": "已实施",
                                "gap_level": "low",
                                "improvement_priority": "low"
                            }
                        ]
                        
                        gap = ComplianceGapAnalysis(
                            assessment_id=assessment.id,
                            standard_name=standard_info["name"],
                            standard_version=standard_info["version"],
                            gap_items=gap_items,
                            compliance_rate=standard_info["compliance_rate"],
                            gap_summary=f"根据{standard_info['name']}标准要求，当前合规率为{standard_info['compliance_rate']:.1%}。主要差距集中在数据分类分级管理、应急预案制定等方面。",
                            improvement_suggestions=[
                                {
                                    "suggestion": "完善数据分类分级管理制度",
                                    "priority": "high",
                                    "estimated_time": "30天",
                                    "estimated_cost": 50000
                                },
                                {
                                    "suggestion": "制定数据安全事件应急预案",
                                    "priority": "high",
                                    "estimated_time": "15天",
                                    "estimated_cost": 30000
                                },
                                {
                                    "suggestion": "加强数据访问权限控制",
                                    "priority": "medium",
                                    "estimated_time": "60天",
                                    "estimated_cost": 100000
                                }
                            ],
                            analyzed_at=datetime.now() - timedelta(days=3),
                            created_by=admin_user.username
                        )
                        session.add(gap)
                        print(f"✓ 创建合规差距分析: {assessment.name} - {standard_info['name']}")
            
            await session.flush()
            
            # 10. 创建风险处置建议
            print("\n" + "=" * 60)
            print("10. 创建风险处置建议")
            print("=" * 60)
            
            for assessment in assessments[:2]:
                # 获取该评估的风险项
                risk_items_result = await session.execute(
                    select(RiskItem).where(RiskItem.assessment_id == assessment.id)
                )
                assessment_risk_items = risk_items_result.scalars().all()
                
                for risk_item in assessment_risk_items[:5]:  # 为前5个高风险项创建处置建议
                    result = await session.execute(
                        select(DisposalSuggestion).where(
                            DisposalSuggestion.risk_item_id == risk_item.id
                        )
                    )
                    suggestion = result.scalar_one_or_none()
                    
                    if not suggestion:
                        suggestion = DisposalSuggestion(
                            suggestion_name=f"处置建议：{risk_item.item_name}",
                            suggestion_code=f"SUGGEST-{risk_item.id}-{random.randint(1000, 9999)}",
                            risk_item_id=risk_item.id,
                            suggestion_type="risk_disposal",
                            description=f"针对 {risk_item.item_name} 的风险处置建议",
                            disposal_measures={
                                "immediate": ["加强访问控制", "实施数据加密"],
                                "short_term": ["更新安全策略", "开展安全培训"],
                                "long_term": ["建立完善的安全体系"]
                            },
                            priority="high" if risk_item.risk_level in [RiskLevel.VERY_HIGH, RiskLevel.HIGH] else "medium",
                            estimated_cost=random.randint(10000, 100000),
                            estimated_time=random.randint(7, 90),
                            created_by=admin_user.username
                        )
                        session.add(suggestion)
                        await session.flush()
                        
                        # 为处置建议创建整改任务
                        task = DisposalTask(
                            task_name=f"整改任务：{risk_item.item_name}",
                            task_code=f"TASK-{suggestion.id}-{random.randint(1000, 9999)}",
                            suggestion_id=suggestion.id,
                            assessment_id=assessment.id,
                            risk_item_id=risk_item.id,
                            description=f"执行 {suggestion.suggestion_name} 的整改措施",
                            disposal_plan={
                                "steps": [
                                    {"step": 1, "action": "加强访问控制", "duration": 7},
                                    {"step": 2, "action": "实施数据加密", "duration": 14},
                                    {"step": 3, "action": "完善审计日志", "duration": 7}
                                ]
                            },
                            assignee_id=random.choice(regular_users).id if regular_users else admin_user.id,
                            status=TaskStatus.IN_PROGRESS if random.random() > 0.5 else TaskStatus.PENDING,
                            priority=suggestion.priority,
                            start_date=datetime.now() - timedelta(days=random.randint(1, 10)),
                            due_date=datetime.now() + timedelta(days=random.randint(30, 90)),
                            created_by=admin_user.username
                        )
                        session.add(task)
                
                print(f"✓ 为评估 {assessment.name} 创建处置建议和任务")
            
            await session.flush()
            
            # 11. 创建报告模板和报告
            print("\n" + "=" * 60)
            print("11. 创建报告模板和报告")
            print("=" * 60)
            
            # 创建报告模板
            template_result = await session.execute(
                select(ReportTemplate).where(ReportTemplate.template_name == "标准评估报告模板")
            )
            template = template_result.scalar_one_or_none()
            
            if not template:
                template = ReportTemplate(
                    template_name="标准评估报告模板",
                    template_code="TEMPLATE-001",
                    report_type=ReportType.ASSESSMENT_REPORT,
                    standard="GB/T 45577-2025",
                    template_content="""
# 数据安全风险评估报告

## 1. 评估概述
{assessment_overview}

## 2. 评估结果
{assessment_results}

## 3. 风险分析
{risk_analysis}

## 4. 处置建议
{disposal_suggestions}

## 5. 结论
{conclusion}
                    """,
                    template_config={"sections": ["overview", "results", "analysis", "suggestions", "conclusion"]},
                    is_standard=True,
                    is_default=True,
                    version="1.0",
                    created_by=admin_user.username
                )
                session.add(template)
                await session.flush()
                print("✓ 创建报告模板")
                
                print(f"✓ 为评估 {assessment.name} 创建处置建议和任务")
            
            await session.flush()
            
            # 11. 创建报告模板和报告
            print("\n" + "=" * 60)
            print("11. 创建报告模板和报告")
            print("=" * 60)
            
            # 创建报告模板
            template_result = await session.execute(
                select(ReportTemplate).where(ReportTemplate.template_name == "标准评估报告模板")
            )
            template = template_result.scalar_one_or_none()
            
            if not template:
                template = ReportTemplate(
                    template_name="标准评估报告模板",
                    template_code="TEMPLATE-001",
                    report_type=ReportType.ASSESSMENT_REPORT,
                    standard="GB/T 45577-2025",
                    template_content="""
# 数据安全风险评估报告

## 1. 评估概述
{assessment_overview}

## 2. 评估结果
{assessment_results}

## 3. 风险分析
{risk_analysis}

## 4. 处置建议
{disposal_suggestions}

## 5. 结论
{conclusion}
                    """,
                    template_config={"sections": ["overview", "results", "analysis", "suggestions", "conclusion"]},
                    is_standard=True,
                    is_default=True,
                    version="1.0",
                    created_by=admin_user.username
                )
                session.add(template)
                await session.flush()
                print("✓ 创建报告模板")
            
            # 为已完成的评估创建报告（至少为有风险项的评估创建报告）
            # 确保至少有一个 COMPLETED 状态的评估有报告
            completed_assessments = [a for a in assessments if a.status == AssessmentStatus.COMPLETED]
            
            # 如果没有 COMPLETED 状态的评估，为第一个有风险项的评估创建报告
            if not completed_assessments and len(assessments) > 0:
                # 将第一个评估标记为 COMPLETED
                assessments[0].status = AssessmentStatus.COMPLETED
                completed_assessments = [assessments[0]]
                print(f"⚠ 将评估 {assessments[0].name} 标记为 COMPLETED 以便生成报告")
            
            for assessment in completed_assessments:
                result = await session.execute(
                    select(Report).where(Report.assessment_id == assessment.id)
                )
                report = result.scalar_one_or_none()
                
                # 如果报告已存在，也更新报告内容
                if report:
                    print(f"⚠ 报告已存在: {assessment.name}，更新报告内容...")
                    # 获取该评估的风险项
                    risk_items_result = await session.execute(
                        select(RiskItem).where(
                            RiskItem.assessment_id == assessment.id,
                            RiskItem.is_deleted == False
                        )
                    )
                    risk_items = risk_items_result.scalars().all()
                    
                    # 生成详细的报告内容（即使没有风险项也生成基础报告）
                    if not risk_items:
                        print(f"⚠ 评估 {assessment.name} 没有风险项，生成基础报告")
                        report.report_content = f"""# {assessment.name} - 数据安全风险评估报告

## 评估概述

### 评估基本信息
- **评估编号**: {assessment.code}
- **评估名称**: {assessment.name}
- **评估开始时间**: {assessment.start_date.strftime('%Y-%m-%d') if assessment.start_date else '未设置'}
- **评估结束时间**: {assessment.end_date.strftime('%Y-%m-%d') if assessment.end_date else '未设置'}
- **评估状态**: 已完成

## 评估结果

本次评估已完成，但尚未识别到风险项。建议继续完善评估流程，确保全面识别数据安全风险。

---
**报告生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**报告版本**: 1.0
"""
                        report.report_data = {
                            "overall_score": 0,
                            "risk_count": 0,
                            "high_risk_count": 0,
                            "medium_risk_count": 0,
                            "low_risk_count": 0,
                            "very_high_risk_count": 0
                        }
                    else:
                        # 生成详细的报告内容
                        high_risk_count = len([r for r in risk_items if r.risk_level in [RiskLevel.HIGH, RiskLevel.VERY_HIGH]])
                        medium_risk_count = len([r for r in risk_items if r.risk_level == RiskLevel.MEDIUM])
                        low_risk_count = len([r for r in risk_items if r.risk_level == RiskLevel.LOW])
                        total_risk_count = len(risk_items)
                        
                        avg_risk_score = sum([r.risk_score for r in risk_items]) / total_risk_count if total_risk_count > 0 else 0
                        
                        report_content = f"""# {assessment.name} - 数据安全风险评估报告

## 1. 评估概述

### 1.1 评估基本信息
- **评估编号**: {assessment.code}
- **评估名称**: {assessment.name}
- **评估开始时间**: {assessment.start_date.strftime('%Y-%m-%d') if assessment.start_date else '未设置'}
- **评估结束时间**: {assessment.end_date.strftime('%Y-%m-%d') if assessment.end_date else '未设置'}
- **评估状态**: 已完成

### 1.2 评估目标
本次评估旨在全面识别和评估组织在数据安全方面的风险，为数据安全管理提供科学依据。

## 2. 评估结果

### 2.1 风险统计
- **风险项总数**: {total_risk_count} 个
- **极高风险**: {len([r for r in risk_items if r.risk_level == RiskLevel.VERY_HIGH])} 个
- **高风险**: {len([r for r in risk_items if r.risk_level == RiskLevel.HIGH])} 个
- **中风险**: {medium_risk_count} 个
- **低风险**: {low_risk_count} 个

### 2.2 总体风险评分
- **平均风险评分**: {(avg_risk_score * 100):.1f}%
- **风险等级**: {'极高' if avg_risk_score >= 0.8 else '高' if avg_risk_score >= 0.6 else '中' if avg_risk_score >= 0.4 else '低'}

## 3. 主要风险项

"""
                        
                        # 添加高风险项详情
                        high_risk_items = [r for r in risk_items if r.risk_level in [RiskLevel.HIGH, RiskLevel.VERY_HIGH]][:5]
                        for idx, risk_item in enumerate(high_risk_items, 1):
                            report_content += f"""### 3.{idx} {risk_item.item_name}
- **风险类别**: {risk_item.category.value if hasattr(risk_item.category, 'value') else risk_item.category}
- **风险等级**: {risk_item.risk_level.value if hasattr(risk_item.risk_level, 'value') else risk_item.risk_level}
- **风险评分**: {(risk_item.risk_score * 100):.1f}%
- **可能性**: {(risk_item.possibility * 100):.1f}%
- **影响程度**: {(risk_item.impact * 100):.1f}%
- **评估结果**: {risk_item.assessment_result or '暂无'}

"""
                        
                        report_content += f"""## 4. 风险分析

### 4.1 风险分布
根据评估结果，组织在数据安全管理方面存在以下主要风险：
- 高风险及以上风险项占比: {(high_risk_count / total_risk_count * 100):.1f}% (共 {high_risk_count} 项)
- 中风险项占比: {(medium_risk_count / total_risk_count * 100):.1f}% (共 {medium_risk_count} 项)
- 低风险项占比: {(low_risk_count / total_risk_count * 100):.1f}% (共 {low_risk_count} 项)

### 4.2 风险趋势
通过本次评估，发现组织在数据安全管理制度、技术防护措施等方面需要进一步加强。

## 5. 处置建议

### 5.1 优先处置事项
1. 立即处置极高风险和高风险项，降低数据安全风险
2. 完善数据安全管理制度体系
3. 加强技术防护措施，提升数据安全保障能力
4. 定期开展数据安全培训和意识提升

### 5.2 长期改进措施
1. 建立数据安全风险评估长效机制
2. 持续优化数据安全管理流程
3. 加强数据安全技术防护能力建设
4. 完善数据安全应急响应机制

## 6. 结论

本次评估共识别出 {total_risk_count} 个风险项，其中高风险及以上风险项 {high_risk_count} 个。建议组织：
1. 优先处置高风险项，降低数据安全风险
2. 建立完善的数据安全管理体系
3. 加强技术防护和人员培训
4. 定期开展风险评估，持续改进

---
**报告生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**报告版本**: 1.0
"""
                        
                        # 更新报告内容
                        report.report_content = report_content
                        report.report_data = {
                            "overall_score": avg_risk_score,
                            "risk_count": total_risk_count,
                            "high_risk_count": high_risk_count,
                            "medium_risk_count": medium_risk_count,
                            "low_risk_count": low_risk_count,
                            "very_high_risk_count": len([r for r in risk_items if r.risk_level == RiskLevel.VERY_HIGH])
                        }
                        report.status = ReportStatus.PUBLISHED
                        print(f"✓ 更新报告内容: {assessment.name} (包含 {total_risk_count} 个风险项)")
                else:  # 报告不存在，创建新报告
                    # 获取该评估的风险项
                    risk_items_result = await session.execute(
                        select(RiskItem).where(
                            RiskItem.assessment_id == assessment.id,
                            RiskItem.is_deleted == False
                        )
                    )
                    risk_items = risk_items_result.scalars().all()
                    
                    # 生成详细的报告内容
                    high_risk_count = len([r for r in risk_items if r.risk_level in [RiskLevel.HIGH, RiskLevel.VERY_HIGH]])
                    medium_risk_count = len([r for r in risk_items if r.risk_level == RiskLevel.MEDIUM])
                    low_risk_count = len([r for r in risk_items if r.risk_level == RiskLevel.LOW])
                    total_risk_count = len(risk_items)
                    
                    avg_risk_score = sum([r.risk_score for r in risk_items]) / total_risk_count if total_risk_count > 0 else 0
                    
                    report_content = f"""# {assessment.name} - 数据安全风险评估报告

## 1. 评估概述

### 1.1 评估基本信息
- **评估编号**: {assessment.code}
- **评估名称**: {assessment.name}
- **评估开始时间**: {assessment.start_date.strftime('%Y-%m-%d') if assessment.start_date else '未设置'}
- **评估结束时间**: {assessment.end_date.strftime('%Y-%m-%d') if assessment.end_date else '未设置'}
- **评估状态**: 已完成

### 1.2 评估目标
本次评估旨在全面识别和评估组织在数据安全方面的风险，为数据安全管理提供科学依据。

## 2. 评估结果

### 2.1 风险统计
- **风险项总数**: {total_risk_count} 个
- **极高风险**: {len([r for r in risk_items if r.risk_level == RiskLevel.VERY_HIGH])} 个
- **高风险**: {len([r for r in risk_items if r.risk_level == RiskLevel.HIGH])} 个
- **中风险**: {medium_risk_count} 个
- **低风险**: {low_risk_count} 个

### 2.2 总体风险评分
- **平均风险评分**: {(avg_risk_score * 100):.1f}%
- **风险等级**: {'极高' if avg_risk_score >= 0.8 else '高' if avg_risk_score >= 0.6 else '中' if avg_risk_score >= 0.4 else '低'}

## 3. 主要风险项

"""
                    
                    # 添加高风险项详情
                    high_risk_items = [r for r in risk_items if r.risk_level in [RiskLevel.HIGH, RiskLevel.VERY_HIGH]][:5]
                    for idx, risk_item in enumerate(high_risk_items, 1):
                        report_content += f"""### 3.{idx} {risk_item.item_name}
- **风险类别**: {risk_item.category.value if hasattr(risk_item.category, 'value') else risk_item.category}
- **风险等级**: {risk_item.risk_level.value if hasattr(risk_item.risk_level, 'value') else risk_item.risk_level}
- **风险评分**: {(risk_item.risk_score * 100):.1f}%
- **可能性**: {(risk_item.possibility * 100):.1f}%
- **影响程度**: {(risk_item.impact * 100):.1f}%
- **评估结果**: {risk_item.assessment_result or '暂无'}

"""
                    
                    report_content += f"""## 4. 风险分析

### 4.1 风险分布
根据评估结果，组织在数据安全管理方面存在以下主要风险：
- 高风险及以上风险项占比: {(high_risk_count / total_risk_count * 100):.1f}% (共 {high_risk_count} 项)
- 中风险项占比: {(medium_risk_count / total_risk_count * 100):.1f}% (共 {medium_risk_count} 项)
- 低风险项占比: {(low_risk_count / total_risk_count * 100):.1f}% (共 {low_risk_count} 项)

### 4.2 风险趋势
通过本次评估，发现组织在数据安全管理制度、技术防护措施等方面需要进一步加强。

## 5. 处置建议

### 5.1 优先处置事项
1. 立即处置极高风险和高风险项，降低数据安全风险
2. 完善数据安全管理制度体系
3. 加强技术防护措施，提升数据安全保障能力
4. 定期开展数据安全培训和意识提升

### 5.2 长期改进措施
1. 建立数据安全风险评估长效机制
2. 持续优化数据安全管理流程
3. 加强数据安全技术防护能力建设
4. 完善数据安全应急响应机制

## 6. 结论

本次评估共识别出 {total_risk_count} 个风险项，其中高风险及以上风险项 {high_risk_count} 个。建议组织：
1. 优先处置高风险项，降低数据安全风险
2. 建立完善的数据安全管理体系
3. 加强技术防护和人员培训
4. 定期开展风险评估，持续改进

---
**报告生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**报告版本**: 1.0
"""
                    
                    report = Report(
                        report_name=f"{assessment.name}报告",
                        report_code=f"REPORT-{assessment.code}",
                        report_type=ReportType.ASSESSMENT_REPORT,
                        template_id=template.id,
                        assessment_id=assessment.id,
                        status=ReportStatus.PUBLISHED,
                        report_content=report_content,
                        report_data={
                            "overall_score": avg_risk_score,
                            "risk_count": total_risk_count,
                            "high_risk_count": high_risk_count,
                            "medium_risk_count": medium_risk_count,
                            "low_risk_count": low_risk_count,
                            "very_high_risk_count": len([r for r in risk_items if r.risk_level == RiskLevel.VERY_HIGH])
                        },
                        visualization_config={"charts": ["risk_distribution", "trend_analysis"]},
                        generated_at=datetime.now() - timedelta(days=5),
                        published_at=datetime.now() - timedelta(days=3),
                        published_by=admin_user.id,
                        version="1.0",
                        created_by=admin_user.username
                    )
                    session.add(report)
                    print(f"✓ 创建报告: {assessment.name} (包含 {total_risk_count} 个风险项)")
            
            await session.commit()
            
            print("\n" + "=" * 60)
            print("✓ 完整测试数据初始化成功！")
            print("=" * 60)
            print("\n创建的数据统计:")
            print(f"  - 评估目标: {len(targets)} 个")
            print(f"  - 评估项目: {len(assessments)} 个")
            print(f"  - 风险评估项: {len(risk_items_data) * 2} 个")
            print(f"  - 数据资产: {len(assets_data)} 个")
            # 统计风险分析数量
            analysis_count_result = await session.execute(select(RiskAnalysis).where(RiskAnalysis.is_deleted == False))
            analysis_count = len(analysis_count_result.scalars().all())
            trend_count_result = await session.execute(select(RiskTrendAnalysis).where(RiskTrendAnalysis.is_deleted == False))
            trend_count = len(trend_count_result.scalars().all())
            gap_count_result = await session.execute(select(ComplianceGapAnalysis).where(ComplianceGapAnalysis.is_deleted == False))
            gap_count = len(gap_count_result.scalars().all())
            print(f"  - 风险分析: {analysis_count} 个")
            print(f"  - 风险趋势分析: {trend_count} 个")
            print(f"  - 合规差距分析: {gap_count} 个")
            print(f"  - 处置建议和任务: 多个")
            # 统计报告数量
            report_count_result = await session.execute(select(Report).where(Report.is_deleted == False))
            report_count = len(report_count_result.scalars().all())
            print(f"  - 报告: {report_count} 个")
            print("\n现在可以在平台中查看丰富的数据展示了！")
            
        except Exception as e:
            await session.rollback()
            print(f"\n✗ 错误: {e}")
            import traceback
            traceback.print_exc()
            raise
        finally:
            await session.close()


async def main():
    """主函数"""
    print("=" * 60)
    print("初始化完整测试数据（包含评估、风险、资产、报告等）")
    print("=" * 60)
    print()
    
    if not await check_database():
        sys.exit(1)
    
    print()
    
    try:
        await init_full_test_data()
    except Exception as e:
        print(f"\n初始化失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())

