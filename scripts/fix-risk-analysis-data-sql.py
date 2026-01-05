#!/usr/bin/env python3
"""
使用直接 SQL 更新修复风险分析数据，避免 SQLAlchemy 外键问题
"""
import asyncio
import json
import sys
import os

# 获取项目根目录
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'shared'))

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from common.config import settings
from datetime import datetime, timedelta

DATABASE_URL = settings.DATABASE_URL
if "datarisk123" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("datarisk123", "datarisk")

async def fix_data():
    """使用 SQL 直接更新数据"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    
    # 生成风险矩阵配置 JSON
    matrix_config = {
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
    
    # 生成风险趋势数据
    overall_score = 0.65
    risk_trend = [
        {"date": (datetime.now() - timedelta(days=150)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.20))},
        {"date": (datetime.now() - timedelta(days=120)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.18))},
        {"date": (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.15))},
        {"date": (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.12))},
        {"date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.08))},
        {"date": (datetime.now() - timedelta(days=20)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.05))},
        {"date": (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d"), "score": max(0.1, min(1, overall_score - 0.02))},
        {"date": datetime.now().strftime("%Y-%m-%d"), "score": overall_score}
    ]
    
    # 生成完整的 analysis_result
    analysis_result = {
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
        "risk_trend": risk_trend,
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
    
    async with engine.begin() as conn:
        # 更新所有风险分析记录
        # 使用 $1, $2 占位符（asyncpg 风格）
        matrix_config_json = json.dumps(matrix_config, ensure_ascii=False)
        analysis_result_json = json.dumps(analysis_result, ensure_ascii=False)
        
        # 使用原生 SQL 字符串格式化（注意：仅用于受信任的数据）
        update_sql = f"""
            UPDATE risk_analyses 
            SET 
                risk_matrix_config = '{matrix_config_json.replace("'", "''")}'::jsonb,
                analysis_result = '{analysis_result_json.replace("'", "''")}'::jsonb
            WHERE is_deleted = false
        """
        
        result = await conn.execute(text(update_sql))
        
        print(f"✓ 成功更新 {result.rowcount} 条风险分析记录")
        print(f"  - 已添加 risk_matrix_config.matrix 字段")
        print(f"  - 已添加 analysis_result.risk_trend 字段")
    
    await engine.dispose()
    print("\n✓ 数据修复完成！")

if __name__ == "__main__":
    asyncio.run(fix_data())

