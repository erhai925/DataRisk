"""
风险分析服务
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime
import sys
import os
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import get_db
from common.config import settings
import models
import schemas

app = FastAPI(
    title="风险分析服务",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/risk-analyses", response_model=schemas.RiskAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def create_risk_analysis(
    analysis: schemas.RiskAnalysisCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建风险分析"""
    db_analysis = models.RiskAnalysis(**analysis.dict())
    db_analysis.analyzed_at = datetime.utcnow()
    db.add(db_analysis)
    await db.commit()
    await db.refresh(db_analysis)
    
    # 执行风险分析计算
    await calculate_risk_analysis(db_analysis.id, db)
    
    return db_analysis


async def calculate_risk_analysis(analysis_id: int, db: AsyncSession):
    """计算风险分析"""
    from sqlalchemy import select
    # 获取分析对象
    result = await db.execute(
        select(models.RiskAnalysis).where(models.RiskAnalysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        return
    
    # 获取相关风险项
    # 计算总体风险评分和等级
    # 生成风险关联关系
    # 这里实现具体的风险分析算法
    pass


@app.get("/risk-analyses", response_model=List[schemas.RiskAnalysisResponse])
async def list_risk_analyses(
    assessment_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取风险分析列表"""
    import logging
    from sqlalchemy import select
    
    try:
        query = select(models.RiskAnalysis).where(models.RiskAnalysis.is_deleted == False)
        if assessment_id:
            query = query.where(models.RiskAnalysis.assessment_id == assessment_id)
        result = await db.execute(query.offset(skip).limit(limit))
        analyses = result.scalars().all()
        
        logging.info(f"查询到 {len(analyses)} 条风险分析记录")
        
        # 转换为响应模型以确保枚举类型正确序列化
        response_list = []
        for analysis in analyses:
            try:
                # 直接构建响应字典，确保 JSON 字段正确序列化
                import json
                
                # 处理 JSON 字段
                def process_json_field(value):
                    if value is None:
                        return None
                    if isinstance(value, str):
                        try:
                            parsed = json.loads(value)
                            logging.info(f"成功解析 JSON 字符串: {type(parsed)}")
                            return parsed
                        except (json.JSONDecodeError, TypeError) as e:
                            logging.warning(f"JSON 解析失败: {e}, 原始值: {value[:100] if len(str(value)) > 100 else value}")
                            return value
                    # 如果已经是字典或列表，直接返回
                    if isinstance(value, (dict, list)):
                        return value
                    # 其他类型（可能是 SQLAlchemy 的 JSON 类型），尝试转换
                    try:
                        if hasattr(value, '__dict__'):
                            return dict(value)
                        return value
                    except:
                        return value
                
                # 处理 datetime
                def process_datetime(dt):
                    if dt is None:
                        return None
                    if hasattr(dt, 'isoformat'):
                        return dt.isoformat()
                    return dt
                
                response_dict = {
                    "id": analysis.id,
                    "assessment_id": analysis.assessment_id,
                    "analysis_name": analysis.analysis_name,
                    "analysis_type": analysis.analysis_type,
                    "risk_matrix_config": process_json_field(analysis.risk_matrix_config),
                    "risk_thresholds": process_json_field(analysis.risk_thresholds),
                    "overall_risk_score": analysis.overall_risk_score,
                    "overall_risk_level": analysis.overall_risk_level.value if analysis.overall_risk_level else None,
                    "risk_summary": analysis.risk_summary,
                    "analysis_result": process_json_field(analysis.analysis_result),
                    "analyzed_at": process_datetime(analysis.analyzed_at),
                    "created_at": process_datetime(analysis.created_at),
                    "updated_at": process_datetime(analysis.updated_at),
                }
                
                # 调试日志
                matrix_config = response_dict.get('risk_matrix_config')
                analysis_result = response_dict.get('analysis_result')
                
                logging.info(f"风险分析 {analysis.id} 数据:")
                logging.info(f"  - matrix_config 类型: {type(matrix_config)}")
                if isinstance(matrix_config, dict):
                    matrix = matrix_config.get('matrix', [])
                    logging.info(f"  - matrix 存在: {matrix is not None}, 行数: {len(matrix) if matrix else 0}")
                logging.info(f"  - analysis_result 类型: {type(analysis_result)}")
                if isinstance(analysis_result, dict):
                    risk_trend = analysis_result.get('risk_trend', [])
                    logging.info(f"  - risk_trend 存在: {risk_trend is not None}, 点数: {len(risk_trend) if risk_trend else 0}")
                
                response_list.append(response_dict)
            except Exception as e:
                # 如果转换失败，记录错误但继续处理其他项
                logging.error(f"转换风险分析 {analysis.id} 时出错: {str(e)}")
                import traceback
                logging.error(traceback.format_exc())
                continue
        
        logging.info(f"成功转换 {len(response_list)} 条风险分析记录")
        return response_list
    except Exception as e:
        logging.error(f"获取风险分析列表时出错: {str(e)}")
        import traceback
        logging.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"获取风险分析列表失败: {str(e)}")


@app.get("/risk-analyses/{analysis_id}", response_model=schemas.RiskAnalysisResponse)
async def get_risk_analysis(
    analysis_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取风险分析详情"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.RiskAnalysis).where(
            models.RiskAnalysis.id == analysis_id,
            models.RiskAnalysis.is_deleted == False
        )
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="风险分析不存在")
    
    # 转换为响应模型
    import logging
    try:
        response_obj = schemas.RiskAnalysisResponse.from_orm(analysis)
        # 转换为字典以便序列化（Pydantic v2 使用 model_dump，v1 使用 dict）
        if hasattr(response_obj, 'model_dump'):
            return response_obj.model_dump()
        else:
            return response_obj.dict()
    except Exception as e:
        import traceback
        logging.error(f"转换风险分析 {analysis.id} 时出错: {str(e)}")
        logging.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"数据序列化失败: {str(e)}")


@app.get("/risk-analyses/{analysis_id}/relationships", response_model=List[schemas.RiskRelationshipResponse])
async def get_risk_relationships(
    analysis_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取风险关联关系"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.RiskRelationship).where(
            models.RiskRelationship.analysis_id == analysis_id,
            models.RiskRelationship.is_deleted == False
        )
    )
    return result.scalars().all()


@app.post(
    "/compliance-gap-analyses",
    response_model=schemas.ComplianceGapAnalysisResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_compliance_gap_analysis(
    gap_analysis: schemas.ComplianceGapAnalysisCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建合规差距分析"""
    db_gap = models.ComplianceGapAnalysis(**gap_analysis.dict())
    db_gap.analyzed_at = datetime.utcnow()
    db.add(db_gap)
    await db.commit()
    await db.refresh(db_gap)
    return db_gap


@app.get(
    "/compliance-gap-analyses",
    response_model=List[schemas.ComplianceGapAnalysisResponse]
)
async def list_compliance_gap_analyses(
    assessment_id: Optional[int] = None,
    standard_name: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取合规差距分析列表"""
    from sqlalchemy import select
    query = select(models.ComplianceGapAnalysis).where(
        models.ComplianceGapAnalysis.is_deleted == False
    )
    if assessment_id:
        query = query.where(models.ComplianceGapAnalysis.assessment_id == assessment_id)
    if standard_name:
        query = query.where(models.ComplianceGapAnalysis.standard_name == standard_name)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@app.post(
    "/risk-trend-analyses",
    response_model=schemas.RiskTrendAnalysisResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_risk_trend_analysis(
    trend_analysis: schemas.RiskTrendAnalysisCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建风险趋势分析"""
    db_trend = models.RiskTrendAnalysis(**trend_analysis.dict())
    db_trend.analyzed_at = datetime.utcnow()
    db.add(db_trend)
    await db.commit()
    await db.refresh(db_trend)
    return db_trend


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "risk-analysis"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8004,
        reload=settings.DEBUG,
    )

