"""
评估准备管理服务
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import get_db
from common.config import settings

# 导入当前模块的 models 和 schemas
import models
import schemas

app = FastAPI(
    title="评估准备管理服务",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """HTTP异常处理，确保返回JSON格式"""
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理，确保返回JSON格式"""
    from fastapi.responses import JSONResponse
    import traceback
    import logging
    
    logging.error(f"全局异常捕获: {str(exc)}")
    logging.error(traceback.format_exc())
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "type": type(exc).__name__
        }
    )


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "assessment-prep"}


# ========== 评估目标管理 ==========

@app.post("/assessment-targets", response_model=schemas.AssessmentTargetResponse, status_code=status.HTTP_201_CREATED)
async def create_assessment_target(
    target: schemas.AssessmentTargetCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建评估目标"""
    db_target = models.AssessmentTarget(**target.dict())
    db.add(db_target)
    await db.commit()
    await db.refresh(db_target)
    return db_target


@app.get("/assessment-targets", response_model=List[schemas.AssessmentTargetResponse])
async def list_assessment_targets(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取评估目标列表"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.AssessmentTarget).where(models.AssessmentTarget.is_deleted == False)
        .offset(skip).limit(limit)
    )
    return result.scalars().all()


@app.get("/assessment-targets/{target_id}", response_model=schemas.AssessmentTargetResponse)
async def get_assessment_target(
    target_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取评估目标详情"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.AssessmentTarget).where(
            models.AssessmentTarget.id == target_id,
            models.AssessmentTarget.is_deleted == False
        )
    )
    target = result.scalar_one_or_none()
    if not target:
        raise HTTPException(status_code=404, detail="评估目标不存在")
    return target


# ========== 评估管理 ==========

@app.post("/assessments", response_model=schemas.AssessmentResponse, status_code=status.HTTP_201_CREATED)
async def create_assessment(
    assessment: schemas.AssessmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建评估"""
    import logging
    import traceback
    from datetime import datetime
    from sqlalchemy import select
    
    try:
        # 处理日期字段
        assessment_data = assessment.dict()
        
        # 验证 target_id 是否存在
        if 'target_id' not in assessment_data or not assessment_data['target_id']:
            raise HTTPException(status_code=400, detail="评估目标ID不能为空，请先创建评估目标")
        
        # 验证评估目标是否存在
        target_result = await db.execute(
            select(models.AssessmentTarget).where(
                models.AssessmentTarget.id == assessment_data['target_id'],
                models.AssessmentTarget.is_deleted == False
            )
        )
        target = target_result.scalar_one_or_none()
        if not target:
            raise HTTPException(status_code=404, detail=f"评估目标不存在: {assessment_data['target_id']}")
        
        # 确保日期字段格式正确
        if 'start_date' in assessment_data and assessment_data['start_date']:
            if isinstance(assessment_data['start_date'], str):
                try:
                    # 处理 YYYY-MM-DD 格式
                    date_str = assessment_data['start_date']
                    if 'T' in date_str:
                        assessment_data['start_date'] = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    else:
                        assessment_data['start_date'] = datetime.strptime(date_str, '%Y-%m-%d')
                except Exception as e:
                    logging.warning(f"开始日期解析失败: {date_str}, 错误: {e}")
                    assessment_data['start_date'] = None
        
        if 'end_date' in assessment_data and assessment_data['end_date']:
            if isinstance(assessment_data['end_date'], str):
                try:
                    date_str = assessment_data['end_date']
                    if 'T' in date_str:
                        assessment_data['end_date'] = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    else:
                        assessment_data['end_date'] = datetime.strptime(date_str, '%Y-%m-%d')
                except Exception as e:
                    logging.warning(f"结束日期解析失败: {date_str}, 错误: {e}")
                    assessment_data['end_date'] = None
        
        # 设置默认值
        if 'status' not in assessment_data or not assessment_data['status']:
            assessment_data['status'] = models.AssessmentStatus.DRAFT
        elif isinstance(assessment_data['status'], str):
            # 如果status是字符串，转换为枚举
            try:
                assessment_data['status'] = models.AssessmentStatus(assessment_data['status'])
            except:
                assessment_data['status'] = models.AssessmentStatus.DRAFT
        
        # 设置创建人（如果有认证信息）
        if 'created_by' not in assessment_data:
            assessment_data['created_by'] = 'admin'
        
        logging.info(f"创建评估，数据: {assessment_data}")
        db_assessment = models.Assessment(**assessment_data)
        db.add(db_assessment)
        await db.commit()
        await db.refresh(db_assessment)
        logging.info(f"成功创建评估: {db_assessment.id} - {db_assessment.name}")
        return db_assessment
    except HTTPException:
        raise
    except Exception as e:
        error_msg = f"创建评估失败: {str(e)}"
        logging.error(error_msg)
        logging.error(traceback.format_exc())
        raise HTTPException(status_code=400, detail=error_msg)


@app.get("/assessments", response_model=List[schemas.AssessmentResponse])
async def list_assessments(
    skip: int = 0,
    limit: int = 100,
    status: models.AssessmentStatus = None,
    db: AsyncSession = Depends(get_db)
):
    """获取评估列表"""
    from sqlalchemy import select
    query = select(models.Assessment).where(models.Assessment.is_deleted == False)
    if status:
        query = query.where(models.Assessment.status == status)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@app.get("/assessments/{assessment_id}", response_model=schemas.AssessmentResponse)
async def get_assessment(
    assessment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取评估详情"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.Assessment).where(
            models.Assessment.id == assessment_id,
            models.Assessment.is_deleted == False
        )
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(status_code=404, detail="评估不存在")
    return assessment


@app.put("/assessments/{assessment_id}", response_model=schemas.AssessmentResponse)
async def update_assessment(
    assessment_id: int,
    assessment_update: schemas.AssessmentUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新评估"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.Assessment).where(
            models.Assessment.id == assessment_id,
            models.Assessment.is_deleted == False
        )
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(status_code=404, detail="评估不存在")
    
    update_data = assessment_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(assessment, field, value)
    
    await db.commit()
    await db.refresh(assessment)
    return assessment


# ========== 评估范围管理 ==========

@app.post("/assessment-scopes", response_model=schemas.AssessmentScopeResponse, status_code=status.HTTP_201_CREATED)
async def create_assessment_scope(
    scope: schemas.AssessmentScopeCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建评估范围"""
    db_scope = models.AssessmentScope(**scope.dict())
    db.add(db_scope)
    await db.commit()
    await db.refresh(db_scope)
    return db_scope


@app.get("/assessments/{assessment_id}/scope", response_model=schemas.AssessmentScopeResponse)
async def get_assessment_scope(
    assessment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取评估范围"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.AssessmentScope).where(
            models.AssessmentScope.assessment_id == assessment_id,
            models.AssessmentScope.is_deleted == False
        )
    )
    scope = result.scalar_one_or_none()
    if not scope:
        raise HTTPException(status_code=404, detail="评估范围不存在")
    return scope


# ========== 评估团队管理 ==========

@app.post("/assessment-teams", response_model=schemas.AssessmentTeamResponse, status_code=status.HTTP_201_CREATED)
async def create_assessment_team_member(
    team_member: schemas.AssessmentTeamCreate,
    db: AsyncSession = Depends(get_db)
):
    """添加评估团队成员"""
    db_member = models.AssessmentTeam(**team_member.dict())
    db.add(db_member)
    await db.commit()
    await db.refresh(db_member)
    return db_member


@app.get("/assessments/{assessment_id}/team", response_model=List[schemas.AssessmentTeamResponse])
async def get_assessment_team(
    assessment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取评估团队成员列表"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.AssessmentTeam).where(
            models.AssessmentTeam.assessment_id == assessment_id,
            models.AssessmentTeam.is_deleted == False
        )
    )
    return result.scalars().all()


# ========== 评估方案管理 ==========

@app.post("/assessment-plans", response_model=schemas.AssessmentPlanResponse, status_code=status.HTTP_201_CREATED)
async def create_assessment_plan(
    plan: schemas.AssessmentPlanCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建评估方案"""
    db_plan = models.AssessmentPlan(**plan.dict())
    db.add(db_plan)
    await db.commit()
    await db.refresh(db_plan)
    return db_plan


@app.get("/assessments/{assessment_id}/plan", response_model=schemas.AssessmentPlanResponse)
async def get_assessment_plan(
    assessment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取评估方案"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.AssessmentPlan).where(
            models.AssessmentPlan.assessment_id == assessment_id,
            models.AssessmentPlan.is_deleted == False
        )
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="评估方案不存在")
    return plan


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.DEBUG,
    )

