"""
系统配置服务 - 用户管理和认证
"""
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
from typing import Optional, List
import sys
import os
import io

# 添加共享模块路径
sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))

from common.database import get_db
from common.models import User
from common.schemas import (
    UserCreate, UserUpdate, UserResponse, Token, 
    PaginationParams, PaginatedResponse
)
from common.utils import (
    verify_password, get_password_hash, create_access_token,
    verify_token, generate_random_string
)
from common.config import settings

app = FastAPI(
    title="系统配置服务",
    version="1.0.0",
    description="用户管理和认证服务"
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# 验证码存储（生产环境应使用Redis）
captcha_store = {}


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """获取当前用户"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = verify_token(token)
    if payload is None:
        raise credentials_exception
    
    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception
    
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    
    if user is None:
        raise credentials_exception
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用"
        )
    
    return user


async def get_current_active_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前管理员用户"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


def generate_captcha_image(text: str) -> io.BytesIO:
    """生成验证码图片"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        import random
        
        # 创建图片
        width, height = 120, 40
        image = Image.new('RGB', (width, height), color=(255, 255, 255))
        draw = ImageDraw.Draw(image)
        
        # 绘制干扰线
        for _ in range(5):
            x1 = random.randint(0, width)
            y1 = random.randint(0, height)
            x2 = random.randint(0, width)
            y2 = random.randint(0, height)
            draw.line([(x1, y1), (x2, y2)], fill=(random.randint(0, 255), 
                                                   random.randint(0, 255), 
                                                   random.randint(0, 255)), width=1)
        
        # 绘制验证码文字
        font = None
        try:
            # 尝试使用系统字体（macOS）
            font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
        except:
            try:
                # 尝试使用系统字体（Linux）
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
            except:
                try:
                    # 尝试使用默认字体
                    font = ImageFont.load_default()
                except:
                    pass
        
        # 计算文字位置
        if font:
            try:
                text_width = draw.textlength(text, font=font)
            except:
                text_width = len(text) * 12  # 估算宽度
        else:
            text_width = len(text) * 12
        
        text_height = 24
        x = (width - text_width) / 2
        y = (height - text_height) / 2
        
        # 绘制文字
        if font:
            draw.text((x, y), text, fill=(0, 0, 0), font=font)
        else:
            draw.text((x, y), text, fill=(0, 0, 0))
        
        # 添加噪点
        for _ in range(100):
            x = random.randint(0, width)
            y = random.randint(0, height)
            draw.point((x, y), fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
        
        # 保存到内存
        img_io = io.BytesIO()
        image.save(img_io, format='PNG')
        img_io.seek(0)
        return img_io
    except ImportError:
        # 如果没有Pillow，返回错误
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="验证码生成失败，请安装Pillow: pip install Pillow"
        )
    except Exception as e:
        # 其他错误
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"验证码生成失败: {str(e)}"
        )


def generate_captcha_code() -> str:
    """生成验证码文本"""
    import random
    import string
    # 生成4位数字验证码
    return ''.join(random.choices(string.digits, k=4))


@app.get("/api/auth/captcha")
async def get_captcha():
    """获取验证码图片"""
    captcha_id = generate_random_string(16)
    captcha_code = generate_captcha_code()
    
    # 存储验证码（生产环境应使用Redis，设置5分钟过期）
    captcha_store[captcha_id] = {
        "code": captcha_code,
        "expires_at": datetime.utcnow() + timedelta(minutes=5)
    }
    
    # 生成图片
    img_io = generate_captcha_image(captcha_code)
    
    return StreamingResponse(
        img_io,
        media_type="image/png",
        headers={"X-Captcha-Id": captcha_id}
    )


@app.post("/api/auth/login", response_model=Token)
async def login(
    request: Request,
    captcha_id: Optional[str] = None,
    captcha_code: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """用户登录（支持验证码）"""
    # 从请求中获取用户名和密码
    form_data = await request.form()
    username = form_data.get("username")
    password = form_data.get("password")
    
    if not username or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名和密码不能为空"
        )
    
    # 验证验证码
    if captcha_id and captcha_id in captcha_store:
        stored = captcha_store[captcha_id]
        if datetime.utcnow() > stored["expires_at"]:
            del captcha_store[captcha_id]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码已过期"
            )
        if stored["code"].lower() != (captcha_code or "").lower():
            del captcha_store[captcha_id]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码错误"
            )
        # 验证成功后删除验证码
        del captcha_store[captcha_id]
    elif captcha_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码无效"
        )
    
    # 验证用户
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用"
        )
    
    # 更新最后登录时间
    user.last_login = datetime.utcnow()
    await db.commit()
    
    # 生成token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/api/auth/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """用户登出"""
    # 这里可以实现token黑名单机制
    return {"message": "登出成功"}


@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user


# 用户管理API
@app.post("/api/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user: UserCreate,
    current_user: User = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db)
):
    """创建用户（仅管理员）"""
    # 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == user.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在
    result = await db.execute(select(User).where(User.email == user.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已存在"
        )
    
    # 创建用户
    db_user = User(
        username=user.username,
        email=user.email,
        password_hash=get_password_hash(user.password),
        full_name=user.full_name,
        phone=user.phone,
        department=user.department,
        role=user.role,
        is_active=True,
        created_by=current_user.username
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    
    return db_user


@app.get("/api/users", response_model=PaginatedResponse)
async def list_users(
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db)
):
    """获取用户列表（仅管理员）"""
    # 查询总数
    count_result = await db.execute(select(User).where(User.is_deleted == False))
    total = len(count_result.scalars().all())
    
    # 查询分页数据
    offset = (pagination.page - 1) * pagination.page_size
    result = await db.execute(
        select(User)
        .where(User.is_deleted == False)
        .order_by(User.created_at.desc())
        .offset(offset)
        .limit(pagination.page_size)
    )
    users = result.scalars().all()
    
    return {
        "total": total,
        "page": pagination.page,
        "page_size": pagination.page_size,
        "pages": (total + pagination.page_size - 1) // pagination.page_size,
        "items": [UserResponse.from_orm(u) for u in users]
    }


@app.get("/api/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db)
):
    """获取用户详情（仅管理员）"""
    result = await db.execute(select(User).where(User.id == user_id, User.is_deleted == False))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return user


@app.put("/api/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db)
):
    """更新用户（仅管理员）"""
    result = await db.execute(select(User).where(User.id == user_id, User.is_deleted == False))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 更新字段
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    user.updated_by = current_user.username
    user.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(user)
    
    return user


@app.delete("/api/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db)
):
    """删除用户（软删除，仅管理员）"""
    result = await db.execute(select(User).where(User.id == user_id, User.is_deleted == False))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己"
        )
    
    # 软删除
    user.is_deleted = True
    user.deleted_at = datetime.utcnow()
    user.updated_by = current_user.username
    
    await db.commit()
    
    return {"message": "用户已删除"}


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "system-config"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8007,
        reload=settings.DEBUG,
    )

