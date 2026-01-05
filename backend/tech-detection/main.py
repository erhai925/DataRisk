"""
技术检测服务
"""
from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import get_db
from common.config import settings
import models
import schemas

app = FastAPI(
    title="技术检测服务",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ========== 数据资产管理 ==========

@app.post("/data-assets", response_model=schemas.DataAssetResponse, status_code=status.HTTP_201_CREATED)
async def create_data_asset(
    asset: schemas.DataAssetCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建数据资产"""
    db_asset = models.DataAsset(**asset.dict())
    db.add(db_asset)
    await db.commit()
    await db.refresh(db_asset)
    return db_asset


@app.get("/data-assets", response_model=List[schemas.DataAssetResponse])
async def list_data_assets(
    asset_type: Optional[models.AssetType] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取数据资产列表"""
    from sqlalchemy import select
    query = select(models.DataAsset).where(models.DataAsset.is_deleted == False)
    if asset_type:
        query = query.where(models.DataAsset.asset_type == asset_type)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@app.get("/data-assets/{asset_id}", response_model=schemas.DataAssetResponse)
async def get_data_asset(
    asset_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取数据资产详情"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.DataAsset).where(
            models.DataAsset.id == asset_id,
            models.DataAsset.is_deleted == False
        )
    )
    asset = result.scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="数据资产不存在")
    return asset


@app.post("/data-assets/{asset_id}/scan", response_model=schemas.ScanRecordResponse)
async def start_asset_scan(
    asset_id: int,
    scan_config: schemas.ScanConfig,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """启动资产扫描"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.DataAsset).where(
            models.DataAsset.id == asset_id,
            models.DataAsset.is_deleted == False
        )
    )
    asset = result.scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="数据资产不存在")
    
    # 创建扫描记录
    scan_record = models.ScanRecord(
        asset_id=asset_id,
        scan_type=scan_config.scan_type,
        status=models.ScanStatus.PENDING,
        scan_config=scan_config.dict(),
        start_time=datetime.utcnow()
    )
    db.add(scan_record)
    await db.commit()
    await db.refresh(scan_record)
    
    # 后台执行扫描任务
    background_tasks.add_task(execute_scan, scan_record.id, scan_config.dict())
    
    return scan_record


async def execute_scan(scan_record_id: int, scan_config: dict):
    """执行扫描任务（后台任务）"""
    # 这里实现实际的扫描逻辑
    # 可以调用各种扫描工具API
    pass


# ========== 合规性检查 ==========

@app.post("/compliance-checks", response_model=schemas.ComplianceCheckResponse, status_code=status.HTTP_201_CREATED)
async def create_compliance_check(
    check: schemas.ComplianceCheckCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建合规性检查"""
    db_check = models.ComplianceCheck(**check.dict())
    db.add(db_check)
    await db.commit()
    await db.refresh(db_check)
    return db_check


@app.get("/compliance-checks", response_model=List[schemas.ComplianceCheckResponse])
async def list_compliance_checks(
    standard: Optional[str] = None,
    assessment_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取合规性检查列表"""
    from sqlalchemy import select
    query = select(models.ComplianceCheck).where(models.ComplianceCheck.is_deleted == False)
    if standard:
        query = query.where(models.ComplianceCheck.standard == standard)
    if assessment_id:
        query = query.where(models.ComplianceCheck.assessment_id == assessment_id)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


# ========== 敏感数据检测 ==========

@app.get("/sensitive-data", response_model=List[schemas.SensitiveDataResponse])
async def list_sensitive_data(
    asset_id: Optional[int] = None,
    data_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取敏感数据列表"""
    from sqlalchemy import select
    query = select(models.SensitiveData).where(models.SensitiveData.is_deleted == False)
    if asset_id:
        query = query.where(models.SensitiveData.asset_id == asset_id)
    if data_type:
        query = query.where(models.SensitiveData.data_type == data_type)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@app.post("/sensitive-data/detect", response_model=List[schemas.SensitiveDataResponse])
async def detect_sensitive_data(
    detection_config: schemas.SensitiveDataDetectionConfig,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """启动敏感数据检测"""
    # 创建检测任务
    # 后台执行检测
    pass


# ========== 安全控制验证 ==========

@app.post(
    "/security-control-verifications",
    response_model=schemas.SecurityControlVerificationResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_security_control_verification(
    verification: schemas.SecurityControlVerificationCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建安全控制验证"""
    db_verification = models.SecurityControlVerification(**verification.dict())
    db.add(db_verification)
    await db.commit()
    await db.refresh(db_verification)
    return db_verification


# ========== 漏洞管理 ==========

@app.get("/vulnerabilities", response_model=List[schemas.VulnerabilityResponse])
async def list_vulnerabilities(
    asset_id: Optional[int] = None,
    severity: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取漏洞列表"""
    from sqlalchemy import select
    query = select(models.Vulnerability).where(models.Vulnerability.is_deleted == False)
    if asset_id:
        query = query.where(models.Vulnerability.asset_id == asset_id)
    if severity:
        query = query.where(models.Vulnerability.severity == severity)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8003,
        reload=settings.DEBUG,
    )

