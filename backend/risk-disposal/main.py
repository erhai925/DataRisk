"""
风险处置服务
"""
from fastapi import FastAPI, Depends, HTTPException, status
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
    title="风险处置服务",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post(
    "/disposal-suggestions",
    response_model=schemas.DisposalSuggestionResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_disposal_suggestion(
    suggestion: schemas.DisposalSuggestionCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建处置建议"""
    db_suggestion = models.DisposalSuggestion(**suggestion.dict())
    db.add(db_suggestion)
    await db.commit()
    await db.refresh(db_suggestion)
    return db_suggestion


@app.get("/disposal-suggestions", response_model=List[schemas.DisposalSuggestionResponse])
async def list_disposal_suggestions(
    risk_item_id: Optional[int] = None,
    suggestion_type: Optional[str] = None,
    is_standard: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取处置建议列表"""
    from sqlalchemy import select
    query = select(models.DisposalSuggestion).where(
        models.DisposalSuggestion.is_deleted == False
    )
    if risk_item_id:
        query = query.where(models.DisposalSuggestion.risk_item_id == risk_item_id)
    if suggestion_type:
        query = query.where(models.DisposalSuggestion.suggestion_type == suggestion_type)
    if is_standard is not None:
        query = query.where(models.DisposalSuggestion.is_standard == is_standard)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@app.post(
    "/disposal-tasks",
    response_model=schemas.DisposalTaskResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_disposal_task(
    task: schemas.DisposalTaskCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建整改任务"""
    db_task = models.DisposalTask(**task.dict())
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task


@app.get("/disposal-tasks", response_model=List[schemas.DisposalTaskResponse])
async def list_disposal_tasks(
    assessment_id: Optional[int] = None,
    assignee_id: Optional[int] = None,
    status: Optional[models.TaskStatus] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取整改任务列表"""
    from sqlalchemy import select
    query = select(models.DisposalTask).where(models.DisposalTask.is_deleted == False)
    if assessment_id:
        query = query.where(models.DisposalTask.assessment_id == assessment_id)
    if assignee_id:
        query = query.where(models.DisposalTask.assignee_id == assignee_id)
    if status:
        query = query.where(models.DisposalTask.status == status)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@app.put("/disposal-tasks/{task_id}", response_model=schemas.DisposalTaskResponse)
async def update_disposal_task(
    task_id: int,
    task_update: schemas.DisposalTaskUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新整改任务"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.DisposalTask).where(
            models.DisposalTask.id == task_id,
            models.DisposalTask.is_deleted == False
        )
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="整改任务不存在")
    
    update_data = task_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    
    await db.commit()
    await db.refresh(task)
    return task


@app.post(
    "/residual-risk-assessments",
    response_model=schemas.ResidualRiskAssessmentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_residual_risk_assessment(
    assessment: schemas.ResidualRiskAssessmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建残余风险评估"""
    db_assessment = models.ResidualRiskAssessment(**assessment.dict())
    db_assessment.assessed_at = datetime.utcnow()
    if db_assessment.residual_risk_score < db_assessment.original_risk_score:
        db_assessment.risk_reduction_rate = (
            (db_assessment.original_risk_score - db_assessment.residual_risk_score) 
            / db_assessment.original_risk_score
        )
    db.add(db_assessment)
    await db.commit()
    await db.refresh(db_assessment)
    return db_assessment


@app.get(
    "/secondary-risks",
    response_model=List[schemas.SecondaryRiskResponse]
)
async def list_secondary_risks(
    task_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取次生风险列表"""
    from sqlalchemy import select
    query = select(models.SecondaryRisk).where(models.SecondaryRisk.is_deleted == False)
    if task_id:
        query = query.where(models.SecondaryRisk.task_id == task_id)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8005,
        reload=settings.DEBUG,
    )

