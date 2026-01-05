#!/usr/bin/env python3
"""
直接查询数据库检查风险分析数据
"""
import asyncio
import json
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# 导入模型
import sys
import os
import importlib.util

# 获取项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 动态导入 risk-analysis 模块（因为模块名包含连字符）
risk_analysis_path = os.path.join(project_root, "backend", "risk-analysis", "models.py")
spec = importlib.util.spec_from_file_location("risk_analysis_models", risk_analysis_path)
risk_analysis_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(risk_analysis_models)

RiskAnalysis = risk_analysis_models.RiskAnalysis

DATABASE_URL = "postgresql+asyncpg://datarisk:datarisk@localhost:5432/datarisk"

async def check_data():
    """检查风险分析数据"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # 查询所有风险分析
        result = await session.execute(select(RiskAnalysis).where(RiskAnalysis.is_deleted == False))
        analyses = result.scalars().all()
        
        print(f"找到 {len(analyses)} 条风险分析记录\n")
        
        for analysis in analyses:
            print("=" * 60)
            print(f"风险分析 ID: {analysis.id}")
            print(f"名称: {analysis.analysis_name}")
            print(f"评估ID: {analysis.assessment_id}")
            
            # 检查 risk_matrix_config
            print(f"\nrisk_matrix_config:")
            print(f"  类型: {type(analysis.risk_matrix_config)}")
            print(f"  值: {analysis.risk_matrix_config}")
            
            if analysis.risk_matrix_config:
                if isinstance(analysis.risk_matrix_config, str):
                    print("  ⚠ 是字符串，尝试解析...")
                    try:
                        config = json.loads(analysis.risk_matrix_config)
                        print(f"  ✓ 解析成功，类型: {type(config)}")
                        if isinstance(config, dict):
                            matrix = config.get('matrix', [])
                            print(f"  矩阵行数: {len(matrix)}")
                            if matrix:
                                print(f"  矩阵列数: {len(matrix[0]) if matrix[0] else 0}")
                    except Exception as e:
                        print(f"  ✗ 解析失败: {e}")
                elif isinstance(analysis.risk_matrix_config, dict):
                    print("  ✓ 是字典类型")
                    matrix = analysis.risk_matrix_config.get('matrix', [])
                    print(f"  矩阵行数: {len(matrix)}")
                    if matrix:
                        print(f"  矩阵列数: {len(matrix[0]) if matrix[0] else 0}")
                else:
                    print(f"  ⚠ 未知类型: {type(analysis.risk_matrix_config)}")
            
            # 检查 analysis_result
            print(f"\nanalysis_result:")
            print(f"  类型: {type(analysis.analysis_result)}")
            print(f"  值: {analysis.analysis_result}")
            
            if analysis.analysis_result:
                if isinstance(analysis.analysis_result, str):
                    print("  ⚠ 是字符串，尝试解析...")
                    try:
                        result = json.loads(analysis.analysis_result)
                        print(f"  ✓ 解析成功，类型: {type(result)}")
                        if isinstance(result, dict):
                            trend = result.get('risk_trend', [])
                            print(f"  趋势数据点数: {len(trend)}")
                            if trend:
                                print(f"  第一个趋势点: {trend[0]}")
                                print(f"  最后一个趋势点: {trend[-1]}")
                    except Exception as e:
                        print(f"  ✗ 解析失败: {e}")
                elif isinstance(analysis.analysis_result, dict):
                    print("  ✓ 是字典类型")
                    trend = analysis.analysis_result.get('risk_trend', [])
                    print(f"  趋势数据点数: {len(trend)}")
                    if trend:
                        print(f"  第一个趋势点: {trend[0]}")
                        print(f"  最后一个趋势点: {trend[-1]}")
                else:
                    print(f"  ⚠ 未知类型: {type(analysis.analysis_result)}")
            
            print()
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_data())

