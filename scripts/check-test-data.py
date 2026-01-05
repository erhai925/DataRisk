#!/usr/bin/env python3
"""
检查测试数据是否存在
"""
import asyncio
import sys
import os

# 添加共享模块路径
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'shared'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, text
from common.config import settings

# 创建数据库连接
engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def check_table_count(table_name: str, session: AsyncSession) -> int:
    """检查表中的记录数"""
    try:
        result = await session.execute(text(f"SELECT COUNT(*) FROM {table_name} WHERE is_deleted = false"))
        return result.scalar() or 0
    except Exception as e:
        print(f"   ✗ 检查表 {table_name} 失败: {e}")
        return -1


async def main():
    """主函数"""
    print("=" * 60)
    print("检查测试数据")
    print("=" * 60)
    print()
    
    async with AsyncSessionLocal() as session:
        try:
            # 检查基础数据
            print("1. 基础数据:")
            users_count = await check_table_count("users", session)
            orgs_count = await check_table_count("organizations", session)
            print(f"   用户数: {users_count}")
            print(f"   组织数: {orgs_count}")
            
            # 检查评估数据
            print("\n2. 评估数据:")
            targets_count = await check_table_count("assessment_targets", session)
            assessments_count = await check_table_count("assessments", session)
            scopes_count = await check_table_count("assessment_scopes", session)
            teams_count = await check_table_count("assessment_teams", session)
            plans_count = await check_table_count("assessment_plans", session)
            print(f"   评估目标数: {targets_count}")
            print(f"   评估数: {assessments_count}")
            print(f"   评估范围数: {scopes_count}")
            print(f"   评估团队数: {teams_count}")
            print(f"   评估方案数: {plans_count}")
            
            # 检查风险数据
            print("\n3. 风险数据:")
            risk_items_count = await check_table_count("risk_items", session)
            risk_analyses_count = await check_table_count("risk_analyses", session)
            print(f"   风险项数: {risk_items_count}")
            print(f"   风险分析数: {risk_analyses_count}")
            
            # 检查资产数据
            print("\n4. 资产数据:")
            assets_count = await check_table_count("data_assets", session)
            print(f"   数据资产数: {assets_count}")
            
            # 检查报告数据
            print("\n5. 报告数据:")
            reports_count = await check_table_count("reports", session)
            print(f"   报告数: {reports_count}")
            
            # 检查处置数据
            print("\n6. 处置数据:")
            suggestions_count = await check_table_count("disposal_suggestions", session)
            tasks_count = await check_table_count("disposal_tasks", session)
            print(f"   处置建议数: {suggestions_count}")
            print(f"   处置任务数: {tasks_count}")
            
            print("\n" + "=" * 60)
            
            # 总结
            total_data = (
                users_count + orgs_count + targets_count + assessments_count +
                risk_items_count + risk_analyses_count + assets_count +
                reports_count + suggestions_count + tasks_count
            )
            
            if total_data == 0:
                print("⚠ 警告: 未找到任何测试数据！")
                print("\n请运行以下命令初始化测试数据:")
                print("  1. make init-test-data        # 初始化基础数据（用户、组织）")
                print("  2. make init-full-test-data  # 初始化完整测试数据")
            elif assessments_count == 0 or risk_items_count == 0:
                print("⚠ 警告: 部分测试数据缺失！")
                print("\n请运行以下命令初始化完整测试数据:")
                print("  make init-full-test-data")
            else:
                print("✓ 测试数据已存在")
                print(f"  总计: {total_data} 条记录")
            
            print("=" * 60)
            
        except Exception as e:
            print(f"\n✗ 错误: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())





