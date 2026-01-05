#!/usr/bin/env python3
"""
验证风险分析数据是否正确生成
"""
import asyncio
import json
import sys
import os
import importlib.util

# 获取项目根目录
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'shared'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from common.config import settings

# 动态导入 risk-analysis 模块
risk_analysis_path = os.path.join(PROJECT_ROOT, "backend", "risk-analysis", "models.py")
spec = importlib.util.spec_from_file_location("risk_analysis_models", risk_analysis_path)
risk_analysis_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(risk_analysis_models)
RiskAnalysis = risk_analysis_models.RiskAnalysis

# 使用 settings 的数据库 URL
# 使用 settings 的数据库 URL，但需要修改密码（如果配置中的密码不对）
DATABASE_URL = settings.DATABASE_URL
# 如果配置中的密码是 datarisk123，但实际是 datarisk，需要替换
if "datarisk123" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("datarisk123", "datarisk")

async def verify_data():
    """验证风险分析数据"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        result = await session.execute(select(RiskAnalysis).where(RiskAnalysis.is_deleted == False))
        analyses = result.scalars().all()
        
        print(f"找到 {len(analyses)} 条风险分析记录\n")
        
        if len(analyses) == 0:
            print("❌ 没有风险分析数据，请运行: make init-full-test-data")
            await engine.dispose()
            return
        
        all_valid = True
        
        for analysis in analyses:
            print("=" * 60)
            print(f"风险分析 ID: {analysis.id}")
            print(f"名称: {analysis.analysis_name}")
            
            # 检查 risk_matrix_config
            matrix_config = analysis.risk_matrix_config
            print(f"\nrisk_matrix_config:")
            print(f"  类型: {type(matrix_config)}")
            
            if matrix_config is None:
                print("  ❌ 为空")
                all_valid = False
            else:
                if isinstance(matrix_config, str):
                    try:
                        matrix_config = json.loads(matrix_config)
                        print("  ⚠ 是字符串，已解析为字典")
                    except:
                        print("  ❌ 是字符串但解析失败")
                        all_valid = False
                        continue
                
                if isinstance(matrix_config, dict):
                    matrix = matrix_config.get('matrix', [])
                    if matrix and len(matrix) > 0:
                        print(f"  ✓ 矩阵数据存在，行数: {len(matrix)}")
                        print(f"  ✓ 第一行列数: {len(matrix[0]) if matrix[0] else 0}")
                    else:
                        print("  ❌ 矩阵数据为空或不存在")
                        all_valid = False
                else:
                    print(f"  ❌ 不是字典类型: {type(matrix_config)}")
                    all_valid = False
            
            # 检查 analysis_result
            analysis_result = analysis.analysis_result
            print(f"\nanalysis_result:")
            print(f"  类型: {type(analysis_result)}")
            
            if analysis_result is None:
                print("  ❌ 为空")
                all_valid = False
            else:
                if isinstance(analysis_result, str):
                    try:
                        analysis_result = json.loads(analysis_result)
                        print("  ⚠ 是字符串，已解析为字典")
                    except:
                        print("  ❌ 是字符串但解析失败")
                        all_valid = False
                        continue
                
                if isinstance(analysis_result, dict):
                    trend = analysis_result.get('risk_trend', [])
                    if trend and len(trend) > 0:
                        print(f"  ✓ 趋势数据存在，点数: {len(trend)}")
                        print(f"  ✓ 第一个趋势点: {trend[0]}")
                        print(f"  ✓ 最后一个趋势点: {trend[-1]}")
                    else:
                        print("  ❌ 趋势数据为空或不存在")
                        all_valid = False
                else:
                    print(f"  ❌ 不是字典类型: {type(analysis_result)}")
                    all_valid = False
            
            print()
        
        if all_valid:
            print("=" * 60)
            print("✓ 所有数据验证通过！")
            print("=" * 60)
        else:
            print("=" * 60)
            print("❌ 部分数据验证失败，请重新运行: make init-full-test-data")
            print("=" * 60)
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(verify_data())

