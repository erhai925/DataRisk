# 部署文档

## 1. 环境要求

### 1.1 系统要求

- 操作系统: Linux (Ubuntu 20.04+ / CentOS 7+)
- CPU: 4核+
- 内存: 8GB+
- 磁盘: 100GB+

### 1.2 软件要求

- Docker 20.10+
- Docker Compose 2.0+ (或 docker-compose 1.29+)
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+
- RabbitMQ 3.9+

### 1.3 安装 Docker

**重要**: 首先必须安装 Docker，Docker Compose 是 Docker 的一部分。

#### 方式1: Docker Desktop (推荐，适用于 macOS/Windows)

1. 下载并安装 Docker Desktop:
   - macOS: https://www.docker.com/products/docker-desktop
   - Windows: https://www.docker.com/products/docker-desktop

2. 启动 Docker Desktop 应用

3. 等待 Docker 启动完成（系统托盘图标显示运行中）

4. 验证安装:
   ```bash
   docker --version
   docker ps
   ```

#### 方式2: 命令行安装 (Linux)

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo systemctl start docker
sudo systemctl enable docker

# CentOS/RHEL
sudo yum install -y docker
sudo systemctl start docker
sudo systemctl enable docker
```

#### 方式3: 使用 Homebrew (macOS)

```bash
brew install --cask docker
# 然后启动 Docker Desktop 应用
```

**检查 Docker 安装**:
```bash
cd /Users/yue/CursorTest/DataRisk
./scripts/check-docker.sh
# 或
make check-docker
```

### 1.4 安装 Docker Compose

Docker Desktop 已内置 Docker Compose。如果遇到 `docker-compose: command not found` 错误：

**方式1: Docker Desktop (推荐)**
- 安装 Docker Desktop，它内置了 `docker compose` 命令
- 下载: https://www.docker.com/products/docker-desktop

**方式2: 独立安装 docker-compose**
```bash
# Linux
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# macOS (使用 Homebrew)
brew install docker-compose

# 验证安装
docker-compose --version
```

**注意**: 
- Docker Desktop 使用 `docker compose`（无连字符）
- 独立安装使用 `docker-compose`（有连字符）
- 文档中两种格式都支持

## 2. 快速开始

### 2.1 配置环境变量

```bash
cd /Users/yue/CursorTest/DataRisk
cp .env.example .env
# 编辑 .env 文件，配置数据库、Redis等连接信息
```

### 2.2 启动基础设施

```bash
cd /Users/yue/CursorTest/DataRisk
# 使用 docker compose (Docker Desktop，推荐)
docker compose up -d
# 或使用 docker-compose (独立安装)
docker-compose up -d
```

这将启动:
- PostgreSQL (端口: 5432)
- Redis (端口: 6379)
- RabbitMQ (端口: 5672, 管理界面: 15672)

### 2.3 初始化数据库

```bash
cd /Users/yue/CursorTest/DataRisk/backend/api-gateway
python -m alembic upgrade head
```

### 2.4 启动后端服务

```bash
# 启动API网关
cd /Users/yue/CursorTest/DataRisk/backend/api-gateway
uvicorn main:app --host 0.0.0.0 --port 8000

# 启动评估准备服务
cd /Users/yue/CursorTest/DataRisk/backend/assessment-prep
uvicorn main:app --host 0.0.0.0 --port 8001

# 启动风险评估服务
cd /Users/yue/CursorTest/DataRisk/backend/risk-assessment
uvicorn main:app --host 0.0.0.0 --port 8002

# 启动技术检测服务
cd /Users/yue/CursorTest/DataRisk/backend/tech-detection
uvicorn main:app --host 0.0.0.0 --port 8003

# 启动风险分析服务
cd /Users/yue/CursorTest/DataRisk/backend/risk-analysis
uvicorn main:app --host 0.0.0.0 --port 8004

# 启动风险处置服务
cd /Users/yue/CursorTest/DataRisk/backend/risk-disposal
uvicorn main:app --host 0.0.0.0 --port 8005

# 启动报告服务
cd /Users/yue/CursorTest/DataRisk/backend/report
uvicorn main:app --host 0.0.0.0 --port 8006
```

### 2.5 启动前端

```bash
cd /Users/yue/CursorTest/DataRisk/frontend
npm install
npm run dev
```

前端将在 http://localhost:3000 启动

## 3. 生产环境部署

### 3.1 使用Docker部署

#### 3.1.1 构建镜像

```bash
cd /Users/yue/CursorTest/DataRisk
# 构建后端服务镜像
docker build -t datarisk-api-gateway:latest -f /Users/yue/CursorTest/DataRisk/backend/api-gateway/Dockerfile /Users/yue/CursorTest/DataRisk
docker build -t datarisk-assessment-prep:latest -f /Users/yue/CursorTest/DataRisk/backend/assessment-prep/Dockerfile /Users/yue/CursorTest/DataRisk
# ... 其他服务类似

# 构建前端镜像
docker build -t datarisk-frontend:latest -f /Users/yue/CursorTest/DataRisk/frontend/Dockerfile /Users/yue/CursorTest/DataRisk
```

#### 3.1.2 使用Docker Compose部署

```bash
cd /Users/yue/CursorTest/DataRisk
# 使用 docker compose (Docker Desktop)
docker compose -f docker-compose.prod.yml up -d
# 或使用 docker-compose (独立安装)
docker-compose -f docker-compose.prod.yml up -d
```

### 3.2 使用Kubernetes部署

参考 `/Users/yue/CursorTest/DataRisk/k8s/` 目录下的配置文件

### 3.3 Nginx配置

```nginx
upstream api_backend {
    server localhost:8000;
}

server {
    listen 80;
    server_name datarisk.example.com;

    # 前端
    location / {
        root /var/www/datarisk-frontend;
        try_files $uri $uri/ /index.html;
    }

    # API代理
    location /api {
        proxy_pass http://api_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## 4. 配置说明

### 4.1 数据库配置

- 生产环境建议使用主从复制
- 配置连接池大小
- 启用慢查询日志

### 4.2 Redis配置

- 生产环境建议使用集群模式
- 配置持久化策略
- 设置内存限制

### 4.3 安全配置

- 修改默认密码
- 配置HTTPS证书
- 设置防火墙规则
- 启用审计日志

## 5. 备份与恢复

### 5.1 数据库备份

```bash
# 备份
cd /Users/yue/CursorTest/DataRisk
pg_dump -U datarisk datarisk > /Users/yue/CursorTest/DataRisk/backup_$(date +%Y%m%d).sql

# 恢复
cd /Users/yue/CursorTest/DataRisk
psql -U datarisk datarisk < /Users/yue/CursorTest/DataRisk/backup_20250101.sql
```

### 5.2 文件备份

```bash
# 备份上传文件
cd /Users/yue/CursorTest/DataRisk
tar -czf /Users/yue/CursorTest/DataRisk/uploads_backup_$(date +%Y%m%d).tar.gz /Users/yue/CursorTest/DataRisk/uploads/
```

## 6. 监控与维护

### 6.1 健康检查

```bash
# 检查服务状态
curl http://localhost:8000/health

# 检查数据库连接
psql -U datarisk -d datarisk -c "SELECT 1"
```

### 6.2 日志查看

```bash
# 查看服务日志
cd /Users/yue/CursorTest/DataRisk
# 使用 docker compose (Docker Desktop)
docker compose logs -f api-gateway
# 或使用 docker-compose (独立安装)
docker-compose logs -f api-gateway

# 查看应用日志
tail -f /Users/yue/CursorTest/DataRisk/logs/app.log
```

### 6.3 性能监控

- 使用Prometheus收集指标
- 使用Grafana可视化监控
- 配置告警规则

## 7. 故障排查

### 7.1 常见问题

1. **服务无法启动**
   - 检查端口是否被占用
   - 检查数据库连接
   - 查看日志文件

2. **数据库连接失败**
   - 检查数据库服务状态
   - 检查连接配置
   - 检查网络连通性

3. **前端无法访问后端**
   - 检查CORS配置
   - 检查API网关路由
   - 检查防火墙规则

## 8. 升级指南

### 8.1 版本升级

1. 备份数据库和文件
2. 停止服务
3. 更新代码
4. 运行数据库迁移
5. 重启服务
6. 验证功能

### 8.2 回滚方案

1. 恢复数据库备份
2. 恢复代码版本
3. 重启服务

