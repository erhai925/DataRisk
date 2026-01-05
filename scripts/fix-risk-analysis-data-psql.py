#!/usr/bin/env python3
"""
使用 psql 命令直接更新数据（最简单可靠的方式）
"""
import json
import subprocess
import sys
import os
from datetime import datetime, timedelta

# 获取项目根目录
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'shared'))

from common.config import settings

# 从 DATABASE_URL 提取连接信息
DATABASE_URL = settings.DATABASE_URL
if "datarisk123" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("datarisk123", "datarisk")

# 解析数据库连接信息
# postgresql+asyncpg://datarisk:datarisk@localhost:5432/datarisk
import re
match = re.match(r'postgresql\+asyncpg://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)', DATABASE_URL)
if not match:
    print("无法解析数据库连接信息")
    sys.exit(1)

db_user, db_password, db_host, db_port, db_name = match.groups()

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

# 转换为 JSON 字符串并转义单引号
matrix_config_json = json.dumps(matrix_config, ensure_ascii=False).replace("'", "''")
analysis_result_json = json.dumps(analysis_result, ensure_ascii=False).replace("'", "''")

# 构建 SQL 命令
sql = f"""
UPDATE risk_analyses 
SET 
    risk_matrix_config = '{matrix_config_json}'::jsonb,
    analysis_result = '{analysis_result_json}'::jsonb
WHERE is_deleted = false;
"""

# 使用 psql 执行 SQL
print("正在更新风险分析数据...")
print(f"数据库: {db_name}@{db_host}:{db_port}")
print(f"用户: {db_user}")

# 设置 PGPASSWORD 环境变量
env = os.environ.copy()
env['PGPASSWORD'] = db_password

# 执行 psql 命令
cmd = [
    'psql',
    '-h', db_host,
    '-p', db_port,
    '-U', db_user,
    '-d', db_name,
    '-c', sql
]

try:
    result = subprocess.run(cmd, env=env, capture_output=True, text=True, check=True)
    print("✓ 数据更新成功！")
    print(result.stdout)
except subprocess.CalledProcessError as e:
    print("✗ 数据更新失败！")
    print(f"错误: {e.stderr}")
    sys.exit(1)






