#!/usr/bin/env python3
"""
初始化测试数据脚本
"""
import asyncio
import sys
import os
from datetime import datetime

# 添加共享模块路径
sys.path.append(os.path.join(os.path.dirname(__file__), '../shared'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError
from common.config import settings
from common.models import User, Organization
from common.utils import get_password_hash

# 创建数据库连接
engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def check_database():
    """检查数据库连接和表是否存在"""
    try:
        async with AsyncSessionLocal() as session:
            # 测试连接
            await session.execute(text("SELECT 1"))
            print("✓ 数据库连接成功")
            
            # 检查表是否存在
            result = await session.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'users'
                );
            """))
            table_exists = result.scalar()
            
            if not table_exists:
                print("⚠ 数据库表不存在，正在创建...")
                from common.database import init_db
                await init_db()
                print("✓ 数据库表创建完成")
            else:
                print("✓ 数据库表已存在")
            
            return True
    except OperationalError as e:
        error_msg = str(e)
        print(f"\n✗ 数据库连接失败: {error_msg}\n")
        
        if "role" in error_msg.lower() and "does not exist" in error_msg.lower():
            print("=" * 60)
            print("数据库用户不存在！")
            print("=" * 60)
            print("\n请先运行数据库初始化脚本：")
            print("  make init-db-user")
            print("  或")
            print("  ./scripts/init-db-user.sh")
            print("\n如果 PostgreSQL 未运行，请先启动：")
            print("  make start-postgresql")
            print("  或")
            print("  make init-postgresql")
            print("\n如果仍然失败，请手动创建：")
            print("  psql -U postgres")
            print("  CREATE USER datarisk WITH PASSWORD 'datarisk123';")
            print("  CREATE DATABASE datarisk OWNER datarisk;")
            print("  GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;")
            print("  \\q")
        elif "database" in error_msg.lower() and "does not exist" in error_msg.lower():
            print("=" * 60)
            print("数据库不存在！")
            print("=" * 60)
            print("\n请先运行数据库初始化脚本：")
            print("  make setup-local")
            print("  或")
            print("  ./scripts/setup-local.sh")
        else:
            print("\n请检查：")
            print("  1. PostgreSQL 是否正在运行: pg_isready")
            print("  2. 数据库配置是否正确: .env 文件中的 DATABASE_URL")
            print("  3. 数据库用户是否有权限")
        
        return False
    except Exception as e:
        print(f"\n✗ 错误: {e}\n")
        return False


async def init_test_data():
    """初始化测试数据"""
    async with AsyncSessionLocal() as session:
        try:
            # 1. 创建测试组织
            print("创建测试组织...")
            org_result = await session.execute(select(Organization).where(Organization.name == "测试组织"))
            org = org_result.scalar_one_or_none()
            
            if not org:
                org = Organization(
                    name="测试组织",
                    code="TEST_ORG_001",
                    description="用于测试的组织",
                    address="测试地址",
                    contact_person="测试联系人",
                    contact_phone="13800138000",
                    status="active"
                )
                session.add(org)
                await session.flush()
                print(f"✓ 创建组织: {org.name} (ID: {org.id})")
            else:
                print(f"✓ 组织已存在: {org.name} (ID: {org.id})")
            
            # 2. 创建测试用户
            print("\n创建测试用户...")
            test_users = [
                {
                    "username": "admin",
                    "email": "admin@example.com",
                    "password": "admin123",
                    "full_name": "系统管理员",
                    "phone": "13800000001",
                    "department": "IT部门",
                    "role": "admin"
                },
                {
                    "username": "zhangsan",
                    "email": "zhangsan@example.com",
                    "password": "12345678",
                    "full_name": "张三",
                    "phone": "13800000002",
                    "department": "安全部门",
                    "role": "user"
                },
                {
                    "username": "lisi",
                    "email": "lisi@example.com",
                    "password": "12345678",
                    "full_name": "李四",
                    "phone": "13800000003",
                    "department": "合规部门",
                    "role": "user"
                },
                {
                    "username": "wangwu",
                    "email": "wangwu@example.com",
                    "password": "12345678",
                    "full_name": "王五",
                    "phone": "13800000004",
                    "department": "技术部门",
                    "role": "user"
                },
                {
                    "username": "zhaoliu",
                    "email": "zhaoliu@example.com",
                    "password": "12345678",
                    "full_name": "赵六",
                    "phone": "13800000005",
                    "department": "业务部门",
                    "role": "user"
                },
            ]
            
            for user_data in test_users:
                result = await session.execute(select(User).where(User.username == user_data["username"]))
                user = result.scalar_one_or_none()
                
                if not user:
                    user = User(
                        username=user_data["username"],
                        email=user_data["email"],
                        password_hash=get_password_hash(user_data["password"]),
                        full_name=user_data["full_name"],
                        phone=user_data["phone"],
                        department=user_data["department"],
                        role=user_data["role"],
                        is_active=True,
                        created_by="system"
                    )
                    session.add(user)
                    print(f"✓ 创建用户: {user.username} ({user.full_name})")
                else:
                    print(f"✓ 用户已存在: {user.username}")
            
            await session.commit()
            print("\n✓ 测试数据初始化完成！")
            print("\n默认登录账号:")
            print("  管理员: admin / admin123")
            print("  普通用户: zhangsan / 12345678")
            
        except Exception as e:
            await session.rollback()
            print(f"\n✗ 错误: {e}")
            raise
        finally:
            await session.close()


async def main():
    """主函数"""
    print("=" * 50)
    print("初始化测试数据")
    print("=" * 50)
    print()
    
    # 先检查数据库
    print("检查数据库连接...")
    if not await check_database():
        sys.exit(1)
    
    print()
    
    try:
        await init_test_data()
    except Exception as e:
        print(f"\n初始化失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())

