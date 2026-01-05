"""
风险评估服务
"""
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import sys
import os
import logging
import traceback

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import get_db
from common.config import settings
import models
import schemas

app = FastAPI(
    title="风险评估服务",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理"""
    logging.error(f"未处理的异常: {str(exc)}")
    logging.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"服务器内部错误: {str(exc)}",
            "type": type(exc).__name__
        }
    )


# ========== 数据安全管理评估 ==========

@app.post(
    "/security-management-assessments",
    response_model=schemas.SecurityManagementAssessmentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_security_management_assessment(
    assessment: schemas.SecurityManagementAssessmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建数据安全管理评估"""
    db_assessment = models.SecurityManagementAssessment(**assessment.dict())
    db.add(db_assessment)
    await db.commit()
    await db.refresh(db_assessment)
    return db_assessment


@app.get(
    "/security-management-assessments/{assessment_id}",
    response_model=schemas.SecurityManagementAssessmentResponse
)
async def get_security_management_assessment(
    assessment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取数据安全管理评估"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.SecurityManagementAssessment).where(
            models.SecurityManagementAssessment.assessment_id == assessment_id,
            models.SecurityManagementAssessment.is_deleted == False
        )
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(status_code=404, detail="评估不存在")
    return assessment


# ========== 数据处理活动安全评估 ==========

@app.post(
    "/data-processing-activity-assessments",
    response_model=schemas.DataProcessingActivityAssessmentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_data_processing_activity_assessment(
    assessment: schemas.DataProcessingActivityAssessmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建数据处理活动安全评估"""
    db_assessment = models.DataProcessingActivityAssessment(**assessment.dict())
    db.add(db_assessment)
    await db.commit()
    await db.refresh(db_assessment)
    return db_assessment


@app.get(
    "/data-processing-activity-assessments/{assessment_id}",
    response_model=schemas.DataProcessingActivityAssessmentResponse
)
async def get_data_processing_activity_assessment(
    assessment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取数据处理活动安全评估"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.DataProcessingActivityAssessment).where(
            models.DataProcessingActivityAssessment.assessment_id == assessment_id,
            models.DataProcessingActivityAssessment.is_deleted == False
        )
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(status_code=404, detail="评估不存在")
    return assessment


# ========== 数据安全技术评估 ==========

@app.post(
    "/data-security-technology-assessments",
    response_model=schemas.DataSecurityTechnologyAssessmentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_data_security_technology_assessment(
    assessment: schemas.DataSecurityTechnologyAssessmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建数据安全技术评估"""
    db_assessment = models.DataSecurityTechnologyAssessment(**assessment.dict())
    db.add(db_assessment)
    await db.commit()
    await db.refresh(db_assessment)
    return db_assessment


@app.get(
    "/data-security-technology-assessments/{assessment_id}",
    response_model=schemas.DataSecurityTechnologyAssessmentResponse
)
async def get_data_security_technology_assessment(
    assessment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取数据安全技术评估"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.DataSecurityTechnologyAssessment).where(
            models.DataSecurityTechnologyAssessment.assessment_id == assessment_id,
            models.DataSecurityTechnologyAssessment.is_deleted == False
        )
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(status_code=404, detail="评估不存在")
    return assessment


# ========== 个人信息保护评估 ==========

@app.post(
    "/personal-info-protection-assessments",
    response_model=schemas.PersonalInfoProtectionAssessmentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_personal_info_protection_assessment(
    assessment: schemas.PersonalInfoProtectionAssessmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建个人信息保护评估"""
    db_assessment = models.PersonalInfoProtectionAssessment(**assessment.dict())
    db.add(db_assessment)
    await db.commit()
    await db.refresh(db_assessment)
    return db_assessment


@app.get(
    "/personal-info-protection-assessments/{assessment_id}",
    response_model=schemas.PersonalInfoProtectionAssessmentResponse
)
async def get_personal_info_protection_assessment(
    assessment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取个人信息保护评估"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.PersonalInfoProtectionAssessment).where(
            models.PersonalInfoProtectionAssessment.assessment_id == assessment_id,
            models.PersonalInfoProtectionAssessment.is_deleted == False
        )
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(status_code=404, detail="评估不存在")
    return assessment


# ========== 风险评估项 ==========

@app.post(
    "/risk-items",
    response_model=schemas.RiskItemResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_risk_item(
    item: schemas.RiskItemCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建风险评估项"""
    from datetime import datetime
    db_item = models.RiskItem(**item.dict())
    db_item.assessed_at = datetime.utcnow()
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item


@app.get(
    "/risk-items",
    response_model=List[schemas.RiskItemResponse]
)
async def list_risk_items(
    assessment_id: Optional[int] = Query(None, description="评估ID"),
    category: Optional[models.AssessmentCategory] = Query(None, description="评估类别"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """获取风险评估项列表"""
    try:
        from sqlalchemy import select
        query = select(models.RiskItem).where(models.RiskItem.is_deleted == False)
        if assessment_id:
            query = query.where(models.RiskItem.assessment_id == assessment_id)
        if category:
            query = query.where(models.RiskItem.category == category)
        result = await db.execute(query.offset(skip).limit(limit))
        items = result.scalars().all()
        
        # 转换为响应模型以确保枚举类型正确序列化
        response_list = []
        for item in items:
            try:
                # 手动构建响应对象，处理枚举类型
                item_dict = {
                    "id": item.id,
                    "assessment_id": item.assessment_id,
                    "category": item.category.value if hasattr(item.category, 'value') else str(item.category),
                    "sub_category": item.sub_category,
                    "item_name": item.item_name,
                    "item_code": item.item_code,
                    "description": item.description,
                    "assessment_result": item.assessment_result,
                    "risk_score": item.risk_score,
                    "risk_level": item.risk_level.value if item.risk_level and hasattr(item.risk_level, 'value') else (str(item.risk_level) if item.risk_level else None),
                    "possibility": item.possibility,
                    "impact": item.impact,
                    "evidence": item.evidence,
                    "assessor_id": item.assessor_id,
                    "assessed_at": item.assessed_at.isoformat() if item.assessed_at else None,
                    "created_at": item.created_at.isoformat() if item.created_at else None,
                    "updated_at": item.updated_at.isoformat() if item.updated_at else None,
                }
                response_list.append(item_dict)
            except Exception as e:
                logging.error(f"转换风险项 {item.id} 时出错: {str(e)}")
                logging.error(traceback.format_exc())
                continue
        
        return response_list
    except Exception as e:
        logging.error(f"获取风险项列表时出错: {str(e)}")
        logging.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"获取风险项列表失败: {str(e)}")


@app.get(
    "/risk-items/{item_id}",
    response_model=schemas.RiskItemResponse
)
async def get_risk_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取风险评估项详情"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.RiskItem).where(
            models.RiskItem.id == item_id,
            models.RiskItem.is_deleted == False
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="风险评估项不存在")
    return item


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "risk-assessment"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,
        reload=settings.DEBUG,
    )

