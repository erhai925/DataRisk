"""
API网关服务
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.routing import APIRoute
from contextlib import asynccontextmanager
import sys
import os
import httpx

# 添加共享模块路径
sys.path.append(os.path.join(os.path.dirname(__file__), '../../shared'))

from common.config import settings
from common.database import init_db, close_db

# 服务地址配置
SERVICE_URLS = {
    "system-config": "http://localhost:8007",
    "assessment-prep": "http://localhost:8001",
    "risk-assessment": "http://localhost:8002",
    "tech-detection": "http://localhost:8003",
    "risk-analysis": "http://localhost:8004",
    "risk-disposal": "http://localhost:8005",
    "report": "http://localhost:8006",
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    await init_db()
    yield
    # 关闭时清理
    await close_db()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="数据安全风险评估管理平台 API 网关",
    lifespan=lifespan,
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应配置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """添加处理时间头"""
    import time
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": str(exc) if settings.DEBUG else "服务器内部错误"
        }
    )


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


async def proxy_request(service_name: str, path: str, request: Request):
    """代理请求到后端服务"""
    if service_name not in SERVICE_URLS:
        raise HTTPException(status_code=404, detail="服务不存在")
    
    service_url = SERVICE_URLS[service_name]
    url = f"{service_url}{path}"
    
    # 获取请求体
    body = await request.body()
    
    # 获取请求头（排除host和connection）
    headers = dict(request.headers)
    headers.pop("host", None)
    headers.pop("connection", None)
    
    # 转发请求
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.request(
                method=request.method,
                url=url,
                headers=headers,
                content=body,
                params=request.query_params,
                timeout=60.0
            )
            
            # 如果是二进制内容（图片、PDF、文件下载等）
            content_type = response.headers.get("content-type", "")
            # 检查响应头中是否有 Content-Disposition（文件下载）- 优先检查这个
            content_disposition = response.headers.get("content-disposition", "")
            is_download = "attachment" in content_disposition.lower() or "filename" in content_disposition.lower()
            
            # 检查是否是文件类型（包括文本文件）
            file_types = [
                "image/",
                "application/pdf",
                "application/octet-stream",
                "application/msword",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "application/zip",
                "text/markdown",
                "text/plain",
            ]
            
            is_file = any(content_type.startswith(file_type) for file_type in file_types)
            
            # 如果是文件下载或文件类型，直接返回文件内容
            if is_download or is_file:
                # 保留所有响应头，特别是文件下载相关的头
                response_headers = {}
                for k, v in response.headers.items():
                    # 保留所有重要的响应头
                    if (k.lower().startswith("x-") or 
                        k.lower() in ["content-type", "content-disposition", "content-length", "content-encoding"]):
                        response_headers[k] = v
                
                # 确保 content-type 正确设置
                if not content_type and is_download:
                    # 如果没有 content-type，根据文件名推断
                    if "filename" in content_disposition:
                        filename = content_disposition.split("filename=")[-1].strip('"')
                        if filename.endswith('.pdf'):
                            content_type = "application/pdf"
                        elif filename.endswith(('.doc', '.docx')):
                            content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        elif filename.endswith('.md'):
                            content_type = "text/markdown"
                
                return StreamingResponse(
                    iter([response.content]),
                    media_type=content_type or "application/octet-stream",
                    headers=response_headers,
                    status_code=response.status_code
                )
            
            # 处理 JSON 响应
            try:
                # 检查内容类型是否为 JSON
                if content_type and "application/json" in content_type.lower():
                    if response.content:
                        try:
                            json_content = response.json()
                        except ValueError as e:
                            # JSON 解析失败，返回错误信息
                            return JSONResponse(
                                content={
                                    "detail": f"后端服务返回了无效的 JSON 响应: {str(e)}",
                                    "status_code": response.status_code,
                                    "raw_content": response.text[:500] if response.text else "空响应"
                                },
                                status_code=502,
                            )
                    else:
                        json_content = {}
                else:
                    # 非 JSON 内容，返回文本
                    return JSONResponse(
                        content={
                            "detail": f"后端服务返回了非 JSON 格式的响应",
                            "content_type": content_type,
                            "status_code": response.status_code,
                            "raw_content": response.text[:500] if response.text else "空响应"
                        },
                        status_code=502,
                    )
                
                return JSONResponse(
                    content=json_content,
                    status_code=response.status_code,
                    headers={k: v for k, v in response.headers.items() 
                            if k.lower() not in ["content-length", "transfer-encoding"]}
                )
            except Exception as json_error:
                # 处理其他可能的错误
                return JSONResponse(
                    content={
                        "detail": f"处理响应时发生错误: {str(json_error)}",
                        "status_code": response.status_code,
                        "raw_content": response.text[:500] if hasattr(response, 'text') and response.text else "无法获取响应内容"
                    },
                    status_code=502,
                )
        except httpx.ConnectError as e:
            # 连接错误，返回 JSON 格式的错误
            return JSONResponse(
                status_code=503,
                content={
                    "detail": f"无法连接到服务 {service_name} ({service_url})",
                    "error": str(e),
                    "service": service_name,
                    "service_url": service_url
                }
            )
        except httpx.RequestError as e:
            # 请求错误，返回 JSON 格式的错误
            return JSONResponse(
                status_code=503,
                content={
                    "detail": f"服务请求失败: {str(e)}",
                    "service": service_name,
                    "service_url": service_url
                }
            )
        except Exception as e:
            # 其他错误，返回 JSON 格式的错误
            return JSONResponse(
                status_code=500,
                content={
                    "detail": f"代理请求时发生错误: {str(e)}",
                    "service": service_name,
                    "service_url": service_url
                }
            )


# 认证相关路由
@app.api_route("/api/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def auth_proxy(path: str, request: Request):
    """认证服务代理"""
    return await proxy_request("system-config", f"/api/auth/{path}", request)


# 用户管理路由 - 需要先定义不带路径参数的路由，避免被 {path:path} 匹配
@app.api_route("/api/users", methods=["GET", "POST"])
async def users_list_proxy(request: Request):
    """用户列表服务代理（GET/POST）"""
    return await proxy_request("system-config", "/api/users", request)


@app.api_route("/api/users/{user_id:int}", methods=["GET", "PUT", "DELETE"])
async def user_detail_proxy(user_id: int, request: Request):
    """用户详情服务代理"""
    return await proxy_request("system-config", f"/api/users/{user_id}", request)


# 评估准备路由
@app.api_route("/api/assessment-prep/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def assessment_prep_proxy(path: str, request: Request):
    """评估准备服务代理"""
    # 确保路径以 / 开头
    if not path.startswith("/"):
        path = f"/{path}"
    return await proxy_request("assessment-prep", path, request)


# 风险评估路由
@app.api_route("/api/risk-assessment/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def risk_assessment_proxy(path: str, request: Request):
    """风险评估服务代理"""
    if not path.startswith("/"):
        path = f"/{path}"
    return await proxy_request("risk-assessment", path, request)


# 技术检测路由
@app.api_route("/api/tech-detection/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def tech_detection_proxy(path: str, request: Request):
    """技术检测服务代理"""
    if not path.startswith("/"):
        path = f"/{path}"
    return await proxy_request("tech-detection", path, request)


# 风险分析路由
@app.api_route("/api/risk-analysis/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def risk_analysis_proxy(path: str, request: Request):
    """风险分析服务代理"""
    # 确保路径以 / 开头
    if not path.startswith("/"):
        path = f"/{path}"
    return await proxy_request("risk-analysis", path, request)


# 风险处置路由
@app.api_route("/api/risk-disposal/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def risk_disposal_proxy(path: str, request: Request):
    """风险处置服务代理"""
    if not path.startswith("/"):
        path = f"/{path}"
    return await proxy_request("risk-disposal", path, request)


# 报告管理路由
@app.api_route("/api/report/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def report_proxy(path: str, request: Request):
    """报告管理服务代理"""
    if not path.startswith("/"):
        path = f"/{path}"
    return await proxy_request("report", path, request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )

