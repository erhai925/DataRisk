"""
报告管理服务
"""
from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime
import sys
import os
import asyncio
import time

sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))
from common.database import get_db
from common.config import settings
import models
import schemas

app = FastAPI(
    title="报告管理服务",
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


@app.post("/report-templates", response_model=schemas.ReportTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_report_template(
    template: schemas.ReportTemplateCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建报告模板"""
    db_template = models.ReportTemplate(**template.dict())
    db.add(db_template)
    await db.commit()
    await db.refresh(db_template)
    return db_template


@app.get("/report-templates", response_model=List[schemas.ReportTemplateResponse])
async def list_report_templates(
    report_type: Optional[models.ReportType] = None,
    is_standard: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取报告模板列表"""
    from sqlalchemy import select
    query = select(models.ReportTemplate).where(models.ReportTemplate.is_deleted == False)
    if report_type:
        query = query.where(models.ReportTemplate.report_type == report_type)
    if is_standard is not None:
        query = query.where(models.ReportTemplate.is_standard == is_standard)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@app.post("/reports", response_model=schemas.ReportResponse, status_code=status.HTTP_201_CREATED)
async def create_report(
    report: schemas.ReportCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """创建报告"""
    db_report = models.Report(**report.dict())
    db.add(db_report)
    await db.commit()
    await db.refresh(db_report)
    
    # 后台生成报告
    background_tasks.add_task(generate_report, db_report.id)
    
    return db_report


async def generate_report(report_id: int):
    """生成报告（后台任务）"""
    # 这里实现报告生成逻辑
    # 1. 获取报告数据
    # 2. 应用模板
    # 3. 生成可视化图表
    # 4. 导出为Word/PDF
    pass


@app.get("/reports", response_model=List[schemas.ReportResponse])
async def list_reports(
    assessment_id: Optional[int] = None,
    report_type: Optional[models.ReportType] = None,
    status: Optional[models.ReportStatus] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取报告列表"""
    import logging
    import traceback
    from sqlalchemy import select
    
    try:
        import time
        start_time = time.time()
        logging.info(f"获取报告列表: assessment_id={assessment_id}, report_type={report_type}, status={status}")
        
        query = select(models.Report).where(models.Report.is_deleted == False)
        if assessment_id:
            query = query.where(models.Report.assessment_id == assessment_id)
        if report_type:
            query = query.where(models.Report.report_type == report_type)
        if status:
            query = query.where(models.Report.status == status)
        
        result = await db.execute(query.offset(skip).limit(limit))
        reports = result.scalars().all()
        
        query_time = time.time() - start_time
        logging.info(f"查询到 {len(reports)} 条报告记录，耗时: {query_time:.2f}秒")
        
        # 手动序列化，确保所有字段正确转换
        response_list = []
        for report in reports:
            try:
                report_dict = {
                    "id": report.id,
                    "report_name": report.report_name,
                    "report_code": report.report_code,
                    "report_type": report.report_type.value if hasattr(report.report_type, 'value') else str(report.report_type),
                    "template_id": report.template_id,
                    "assessment_id": report.assessment_id,
                    "status": report.status.value if hasattr(report.status, 'value') else str(report.status),
                    "report_content": report.report_content,
                    "report_data": report.report_data if isinstance(report.report_data, dict) else None,
                    "visualization_config": report.visualization_config if isinstance(report.visualization_config, dict) else None,
                    "file_path": report.file_path,
                    "file_format": report.file_format,
                    "file_size": report.file_size,
                    "generated_at": report.generated_at.isoformat() if report.generated_at else None,
                    "published_at": report.published_at.isoformat() if report.published_at else None,
                    "published_by": report.published_by,
                    "version": report.version,
                    "parent_report_id": report.parent_report_id,
                    "created_at": report.created_at.isoformat() if report.created_at else None,
                    "updated_at": report.updated_at.isoformat() if report.updated_at else None,
                }
                response_list.append(report_dict)
            except Exception as e:
                logging.error(f"序列化报告 {report.id} 时出错: {str(e)}")
                logging.error(traceback.format_exc())
                continue
        
        total_time = time.time() - start_time
        logging.info(f"成功返回 {len(response_list)} 条报告记录，总耗时: {total_time:.2f}秒")
        return response_list
        
    except asyncio.TimeoutError as e:
        logging.error(f"获取报告列表超时: {str(e)}")
        raise HTTPException(status_code=504, detail="获取报告列表超时，请稍后重试")
    except Exception as e:
        logging.error(f"获取报告列表失败: {str(e)}")
        logging.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"获取报告列表失败: {str(e)}")


@app.get("/reports/{report_id}", response_model=schemas.ReportResponse)
async def get_report(
    report_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取报告详情"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.Report).where(
            models.Report.id == report_id,
            models.Report.is_deleted == False
        )
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    return report


@app.get("/reports/{report_id}/download")
async def download_report(
    report_id: int,
    format: str = "pdf",
    db: AsyncSession = Depends(get_db)
):
    """下载报告 - 支持 MD、PDF、Word 三种格式"""
    import logging
    import traceback
    from sqlalchemy import select
    from fastapi.responses import Response
    
    try:
        result = await db.execute(
            select(models.Report).where(
                models.Report.id == report_id,
                models.Report.is_deleted == False
            )
        )
        report = result.scalar_one_or_none()
        if not report:
            raise HTTPException(status_code=404, detail="报告不存在")
        
        format = format.lower()
        
        # 获取报告内容
        report_content = report.report_content or f"# {report.report_name}\n\n报告编号: {report.report_code}\n\n报告内容为空。"
        
        logging.info(f"开始生成报告下载: ID={report_id}, 格式={format}, 报告名称={report.report_name}")
        
        # 根据格式生成文件
        if format == "md" or format == "markdown":
            # Markdown 格式
            content = report_content.encode('utf-8')
            media_type = "text/markdown"
            filename = f"{report.report_name}.md"
            
        elif format == "pdf":
            # PDF 格式
            try:
                from reportlab.lib.pagesizes import letter, A4
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import inch
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
                from reportlab.pdfbase import pdfmetrics
                from reportlab.pdfbase.ttfonts import TTFont
                from io import BytesIO
                import re
                
                # 创建PDF
                buffer = BytesIO()
                doc = SimpleDocTemplate(buffer, pagesize=A4)
                styles = getSampleStyleSheet()
                
                # 添加中文字体支持（如果可用）
                try:
                    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
                    pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
                    chinese_style = ParagraphStyle(
                        'ChineseStyle',
                        parent=styles['Normal'],
                        fontName='STSong-Light',
                        fontSize=12,
                        leading=14,
                    )
                except:
                    chinese_style = styles['Normal']
                
                # 构建PDF内容
                story = []
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=18,
                    spaceAfter=30,
                )
                
                story.append(Paragraph(report.report_name, title_style))
                story.append(Spacer(1, 0.2*inch))
                
                # 添加报告信息
                info_text = f"<b>报告编号:</b> {report.report_code}<br/>"
                if report.generated_at:
                    info_text += f"<b>生成时间:</b> {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}<br/>"
                story.append(Paragraph(info_text, chinese_style))
                story.append(Spacer(1, 0.3*inch))
                
                # 处理报告内容（简单的Markdown转HTML）
                content_lines = report_content.split('\n')
                for line in content_lines:
                    if line.strip():
                        # 简单的Markdown处理
                        line_html = line
                        line_html = re.sub(r'^# (.+)$', r'<b>\1</b>', line_html)  # 标题
                        line_html = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', line_html)  # 粗体
                        story.append(Paragraph(line_html, chinese_style))
                        story.append(Spacer(1, 0.1*inch))
                
                doc.build(story)
                content = buffer.getvalue()
                buffer.close()
                media_type = "application/pdf"
                filename = f"{report.report_name}.pdf"
                
            except ImportError as e:
                # 如果没有安装reportlab，返回错误提示
                logging.error(f"PDF生成失败 - 缺少库: {str(e)}")
                raise HTTPException(
                    status_code=500, 
                    detail="PDF生成功能需要安装reportlab库。请运行: pip install reportlab"
                )
            except Exception as e:
                # 捕获PDF生成过程中的其他错误
                logging.error(f"PDF生成失败: {str(e)}")
                logging.error(traceback.format_exc())
                raise HTTPException(
                    status_code=500,
                    detail=f"PDF生成失败: {str(e)}"
                )
                
        elif format == "word" or format == "docx":
            # Word 格式
            try:
                from docx import Document
                from docx.shared import Inches, Pt
                from io import BytesIO
                
                # 创建Word文档
                doc = Document()
                
                # 添加标题
                title = doc.add_heading(report.report_name, 0)
                
                # 添加报告信息
                doc.add_paragraph(f"报告编号: {report.report_code}")
                if report.generated_at:
                    doc.add_paragraph(f"生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}")
                
                doc.add_paragraph()  # 空行
                
                # 添加报告内容
                content_lines = report_content.split('\n')
                for line in content_lines:
                    if line.strip():
                        # 简单的Markdown处理
                        if line.startswith('# '):
                            doc.add_heading(line[2:].strip(), level=1)
                        elif line.startswith('## '):
                            doc.add_heading(line[3:].strip(), level=2)
                        elif line.startswith('### '):
                            doc.add_heading(line[4:].strip(), level=3)
                        else:
                            # 移除Markdown格式
                            clean_line = line.replace('**', '').replace('*', '')
                            doc.add_paragraph(clean_line)
                
                # 保存到内存
                buffer = BytesIO()
                doc.save(buffer)
                content = buffer.getvalue()
                buffer.close()
                media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                filename = f"{report.report_name}.docx"
                
            except ImportError as e:
                # 如果没有安装python-docx，返回错误提示
                logging.error(f"Word生成失败 - 缺少库: {str(e)}")
                raise HTTPException(
                    status_code=500, 
                    detail="Word生成功能需要安装python-docx库。请运行: pip install python-docx"
                )
            except Exception as e:
                # 捕获Word生成过程中的其他错误
                logging.error(f"Word生成失败: {str(e)}")
                logging.error(traceback.format_exc())
                raise HTTPException(
                    status_code=500,
                    detail=f"Word生成失败: {str(e)}"
                )
        else:
            raise HTTPException(status_code=400, detail=f"不支持的格式: {format}。支持格式: md, pdf, word")
        
        # 返回文件
        # 确保文件名正确编码（处理中文文件名）
        import urllib.parse
        import re
        
        # 对文件名进行 URL 编码（直接对字符串编码，不要先 encode）
        # 使用 safe='' 来编码所有非 ASCII 字符
        encoded_filename = urllib.parse.quote(filename, safe='')
        
        # 创建一个 ASCII 安全的文件名作为 fallback（移除或替换非 ASCII 字符）
        ascii_filename = re.sub(r'[^\x00-\x7F]+', '_', filename)
        if not ascii_filename or ascii_filename == '_':
            ascii_filename = f"report_{report_id}.{format if format != 'word' else 'docx'}"
        
        logging.info(f"成功生成报告文件: 格式={format}, 文件名={filename}, 大小={len(content)} 字节")
        
        # 构建 Content-Disposition 头
        # 使用 RFC 5987 格式：filename* 用于 UTF-8 编码的文件名
        content_disposition = f'attachment; filename="{ascii_filename}"; filename*=UTF-8\'\'{encoded_filename}'
        
        return Response(
            content=content,
            media_type=media_type,
            headers={
                "Content-Disposition": content_disposition,
                "Content-Type": media_type,
            }
        )
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        # 捕获所有其他异常
        logging.error(f"下载报告时发生错误: {str(e)}")
        logging.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"下载报告失败: {str(e)}"
        )


@app.get("/reports/{report_id}/visualizations", response_model=List[schemas.ReportVisualizationResponse])
async def get_report_visualizations(
    report_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取报告可视化列表"""
    from sqlalchemy import select
    result = await db.execute(
        select(models.ReportVisualization).where(
            models.ReportVisualization.report_id == report_id,
            models.ReportVisualization.is_deleted == False
        )
    )
    return result.scalars().all()


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "report"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8006,
        reload=settings.DEBUG,
    )

