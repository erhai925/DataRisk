"""
通用配置模块
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用基础配置
    APP_NAME: str = "数据安全风险评估管理平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://datarisk:datarisk123@localhost:5432/datarisk"
    DATABASE_ECHO: bool = False
    
    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # RabbitMQ配置
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "datarisk"
    RABBITMQ_PASSWORD: str = "datarisk123"
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8小时，避免频繁过期
    
    # 文件存储
    UPLOAD_DIR: str = "/Users/yue/CursorTest/DataRisk/uploads"
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "/Users/yue/CursorTest/DataRisk/logs/app.log"
    
    # 评估配置
    ASSESSMENT_TIMEOUT_HOURS: int = 24  # 评估超时时间
    RISK_LEVEL_THRESHOLD: dict = {
        "high": 0.7,
        "medium": 0.4,
        "low": 0.1
    }
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

