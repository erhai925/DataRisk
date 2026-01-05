#!/usr/bin/env python3
"""
检查风险分析数据是否存在
"""
import asyncio
import sys
import os
import importlib.util

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'shared'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from common.config import settings

async def check_data():
    """检查风险分析数据"""
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # 使用 importlib 导入模块（因为目录名有连字符）
        
        # 导入 risk-analysis 模块
        spec = importlib.util.spec_from_file_location(
            "risk_analysis_models",
            os.path.join(PROJECT_ROOT, "backend", "risk-analysis", "models.py")
        )
        risk_analysis_models = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(risk_analysis_models)
        RiskAnalysis = risk_analysis_models.RiskAnalysis
        
        # 导入 risk-assessment 模块
        spec = importlib.util.spec_from_file_location(
            "risk_assessment_models",
            os.path.join(PROJECT_ROOT, "backend", "risk-assessment", "models.py")
        )
        risk_assessment_models = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(risk_assessment_models)
        RiskItem = risk_assessment_models.RiskItem
        
        # 导入 assessment-prep 模块
        spec = importlib.util.spec_from_file_location(
            "assessment_prep_models",
            os.path.join(PROJECT_ROOT, "backend", "assessment-prep", "models.py")
        )
        assessment_prep_models = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(assessment_prep_models)
        Assessment = assessment_prep_models.Assessment
        
        # 检查风险分析数据
        result = await session.execute(
            select(RiskAnalysis).where(RiskAnalysis.is_deleted == False)
        )
        analyses = result.scalars().all()
        
        print(f"\n{'='*60}")
        print(f"风险分析数据: {len(analyses)} 条")
        print(f"{'='*60}")
        for analysis in analyses:
            print(f"  - ID: {analysis.id}, 名称: {analysis.analysis_name}")
            print(f"    评估ID: {analysis.assessment_id}, 风险评分: {analysis.overall_risk_score}")
            print(f"    风险等级: {analysis.overall_risk_level}")
            print(f"    分析结果: {bool(analysis.analysis_result)}")
        
        # 检查风险项数据
        risk_items_result = await session.execute(
            select(RiskItem).where(RiskItem.is_deleted == False)
        )
        risk_items = risk_items_result.scalars().all()
        print(f"\n{'='*60}")
        print(f"风险项数据: {len(risk_items)} 条")
        print(f"{'='*60}")
        for item in risk_items[:10]:  # 显示前10个
            level = item.risk_level.value if hasattr(item.risk_level, 'value') else str(item.risk_level)
            print(f"  - ID: {item.id}, 名称: {item.item_name}, 风险等级: {level}, 评分: {item.risk_score}")
        
        # 检查评估数据
        assessments_result = await session.execute(
            select(Assessment).where(Assessment.is_deleted == False)
        )
        assessments = assessments_result.scalars().all()
        print(f"\n{'='*60}")
        print(f"评估数据: {len(assessments)} 条")
        print(f"{'='*60}")
        for assessment in assessments:
            print(f"  - ID: {assessment.id}, 名称: {assessment.name}, 状态: {assessment.status}")
        
        print(f"\n{'='*60}")
        print("总结:")
        print(f"  - 风险分析: {len(analyses)} 条")
        print(f"  - 风险项: {len(risk_items)} 条")
        print(f"  - 评估: {len(assessments)} 条")
        print(f"{'='*60}")
        
        if len(analyses) == 0:
            print("\n⚠ 警告: 没有风险分析数据！")
            print("请运行: make init-full-test-data")
        
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_data())
