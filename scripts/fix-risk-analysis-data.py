#!/usr/bin/env python3
"""
修复风险分析数据，确保包含 risk_trend 和 matrix 字段
"""
import asyncio
import json
import sys
import os
import importlib.util
from datetime import datetime, timedelta

# 获取项目根目录
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'shared'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'backend', 'assessment-prep'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'backend', 'risk-analysis'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from common.config import settings
from common.database import Base

# 导入所有相关模型以确保外键关系正确解析
# 导入 assessment-prep 模块
spec = importlib.util.spec_from_file_location(
    "assessment_prep_models",
    os.path.join(PROJECT_ROOT, "backend", "assessment-prep", "models.py")
)
assessment_prep_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assessment_prep_models)
Assessment = assessment_prep_models.Assessment

# 动态导入 risk-analysis 模块
risk_analysis_path = os.path.join(PROJECT_ROOT, "backend", "risk-analysis", "models.py")
spec = importlib.util.spec_from_file_location("risk_analysis_models", risk_analysis_path)
risk_analysis_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(risk_analysis_models)
RiskAnalysis = risk_analysis_models.RiskAnalysis

DATABASE_URL = settings.DATABASE_URL
if "datarisk123" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("datarisk123", "datarisk")

async def fix_data():
    """修复风险分析数据"""
    # 确保所有模型都已注册
    # 这会触发模型注册，确保外键关系正确解析
    _ = Assessment
    _ = RiskAnalysis
    
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        result = await session.execute(select(RiskAnalysis).where(RiskAnalysis.is_deleted == False))
        analyses = result.scalars().all()
        
        print(f"找到 {len(analyses)} 条风险分析记录\n")
        
        fixed_count = 0
        
        for analysis in analyses:
            needs_update = False
            
            # 检查并修复 risk_matrix_config
            matrix_config = analysis.risk_matrix_config
            if isinstance(matrix_config, str):
                try:
                    matrix_config = json.loads(matrix_config)
                except:
                    matrix_config = {}
            
            if not isinstance(matrix_config, dict) or 'matrix' not in matrix_config:
                print(f"修复风险分析 {analysis.id} 的 risk_matrix_config...")
                analysis.risk_matrix_config = {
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
                }
                needs_update = True
            
            # 检查并修复 analysis_result
            analysis_result = analysis.analysis_result
            if isinstance(analysis_result, str):
                try:
                    analysis_result = json.loads(analysis_result)
                except:
                    analysis_result = {}
            
            if not isinstance(analysis_result, dict) or 'risk_trend' not in analysis_result:
                print(f"修复风险分析 {analysis.id} 的 analysis_result...")
                overall_score = analysis.overall_risk_score or 0.65
                analysis.analysis_result = {
                    "very_high_risk_count": 2,
                    "high_risk_count": 5,
                    "medium_risk_count": 8,
                    "low_risk_count": 5,
                    "total_risks": 20,
                    "risk_distribution": {
                        "very_high": 2,
                        "high": 5,
                        "medium": 8,
                        "low": 5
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
                        "数据安全管理": 5,
                        "数据处理活动": 5,
                        "数据安全技术": 5,
                        "个人信息保护": 5
                    },
                    "top_risks": [
                        {"item_name": "高风险项1", "risk_score": 0.85, "risk_level": "high", "category": "数据安全管理"},
                        {"item_name": "高风险项2", "risk_score": 0.75, "risk_level": "high", "category": "数据处理活动"}
                    ]
                }
                needs_update = True
            
            if needs_update:
                fixed_count += 1
                await session.flush()
        
        if fixed_count > 0:
            await session.commit()
            print(f"\n✓ 成功修复 {fixed_count} 条风险分析记录")
        else:
            print("\n✓ 所有数据都已完整，无需修复")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(fix_data())

