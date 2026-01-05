# 数据安全风险评估管理平台 - 操作手册

## 目录

1. [项目概述](#项目概述)
2. [环境准备](#环境准备)
3. [安装部署](#安装部署)
4. [启动与运行](#启动与运行)
5. [日常操作](#日常操作)
6. [功能使用](#功能使用)
7. [维护管理](#维护管理)
8. [故障排查](#故障排查)
9. [常见问题](#常见问题)

---

## 项目概述

### 平台简介

数据安全风险评估管理平台是基于《GB/T 45577-2025 数据安全风险评估方法》国家标准开发的企业级风险评估管理系统。

### 核心功能

- **评估准备管理**: 评估目标、范围、团队、方案管理
- **风险识别与评估**: 数据安全管理、数据处理活动、技术评估、个人信息保护
- **技术检测能力**: 资产发现、合规扫描、敏感数据检测
- **风险分析与评价**: 风险量化、关联分析、合规差距分析
- **风险处置管理**: 处置建议、整改任务、残余风险评估
- **报告管理**: 报告模板、可视化展示、一键生成

### 技术架构

- **后端**: Python FastAPI (微服务架构)
- **前端**: React + TypeScript
- **数据库**: PostgreSQL 14+
- **缓存**: Redis 6+
- **消息队列**: RabbitMQ 3.9+ (可选)

---

## 环境准备

### 系统要求

#### 硬件要求

- **CPU**: 4核及以上
- **内存**: 8GB 及以上
- **磁盘**: 100GB 及以上可用空间
- **网络**: 稳定的网络连接

#### 软件要求

- **操作系统**: 
  - macOS 10.15+
  - Linux (Ubuntu 20.04+ / CentOS 7+)
- **Python**: 3.10+
- **Node.js**: 18+
- **PostgreSQL**: 14+
- **Redis**: 6+
- **RabbitMQ**: 3.9+ (可选)

### 环境检查

运行环境检查脚本：

```bash
cd /Users/yue/CursorTest/DataRisk
./scripts/setup-local.sh
```

---

## 安装部署

### 第一步: 安装系统依赖

#### macOS

```bash
# 安装 Homebrew (如果未安装)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 如果遇到网络问题，使用国内镜像
export HOMEBREW_BREW_GIT_REMOTE="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git"
export HOMEBREW_CORE_GIT_REMOTE="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git"
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 配置 Homebrew 镜像（解决下载问题）
./scripts/configure-homebrew-mirror.sh

# 安装必需服务
brew install postgresql@14 redis
# RabbitMQ 可选: brew install rabbitmq

# 安装 Python
brew install python@3.11
```

#### Linux (Ubuntu/Debian)

```bash
# 更新包列表
sudo apt-get update

# 安装必需服务
sudo apt-get install postgresql-14 redis-server python3 python3-pip nodejs npm

# 安装 RabbitMQ (可选)
sudo apt-get install rabbitmq-server
```

### 第二步: 初始化数据库

```bash
# 初始化 PostgreSQL
make init-postgresql
# 或
./scripts/init-postgresql.sh

# 如果遇到 Bootstrap 失败
make fix-postgresql
```

### 第三步: 启动服务

```bash
# 启动 PostgreSQL
make start-postgresql
# 或
brew services start postgresql@14

# 启动 Redis
brew services start redis
# 或
sudo systemctl start redis

# 启动 RabbitMQ (可选)
brew services start rabbitmq
# 或
sudo systemctl start rabbitmq-server
```

### 第四步: 初始化项目

```bash
# 运行自动设置脚本
./scripts/setup-local.sh

# 或手动初始化数据库
psql -U postgres -c "CREATE USER datarisk WITH PASSWORD 'datarisk123';"
psql -U postgres -c "CREATE DATABASE datarisk OWNER datarisk;"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;"
```

### 第五步: 安装项目依赖

```bash
# 安装所有依赖（自动检测 pip）
make install

# 或手动安装
# Python 依赖
cd shared
pip3 install -r requirements.txt
# 或使用虚拟环境
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 前端依赖
cd ../frontend
npm install
```

---

## 启动与运行

### 开发环境启动

#### 方式1: 一键启动（推荐）

```bash
make dev-local
```

这将自动：
1. 检查并启动必需服务（PostgreSQL、Redis）
2. 启动所有后端微服务（端口 8000-8006）
3. 启动前端开发服务器（端口 3000）

#### 方式2: 分步启动

```bash
# 1. 检查服务状态
make check-services

# 2. 启动后端服务（每个服务独立终端）
cd backend/api-gateway
uvicorn main:app --reload --port 8000

cd backend/assessment-prep
uvicorn main:app --reload --port 8001

# ... 其他服务类似

# 3. 启动前端
cd frontend
npm run dev
```

### 访问系统

- **前端界面**: http://localhost:3000
- **API 文档**: http://localhost:8000/docs
- **API 网关**: http://localhost:8000
- **RabbitMQ 管理界面**: http://localhost:15672 (如果安装了 RabbitMQ)

### 默认账户

首次使用需要创建管理员账户（通过 API 或数据库直接创建）。

---

## 日常操作

### 服务管理

#### 启动服务

```bash
# 启动所有必需服务
make check-services

# 启动 PostgreSQL
make start-postgresql
# 或
brew services start postgresql@14

# 启动 Redis
brew services start redis
# 或
sudo systemctl start redis
```

#### 停止服务

```bash
# 停止 PostgreSQL
brew services stop postgresql@14
# 或
pg_ctl -D /opt/homebrew/var/postgresql@14 stop

# 停止 Redis
brew services stop redis
# 或
sudo systemctl stop redis
```

#### 查看服务状态

```bash
# 检查所有服务
make check-services

# 检查 PostgreSQL
pg_isready

# 检查 Redis
redis-cli ping

# 检查 RabbitMQ
rabbitmqctl status
```

### 数据库操作

#### 连接数据库

```bash
# 使用 postgres 用户
psql -U postgres

# 使用项目用户
psql -U datarisk -d datarisk
```

#### 数据库备份

```bash
# 备份数据库
pg_dump -U datarisk datarisk > backup_$(date +%Y%m%d).sql

# 备份到指定文件
pg_dump -U datarisk datarisk > /path/to/backup.sql
```

#### 数据库恢复

```bash
# 恢复数据库
psql -U datarisk datarisk < backup_20250101.sql
```

#### 数据库迁移

```bash
# 运行数据库迁移
make migrate

# 或手动运行
cd backend/api-gateway
alembic upgrade head
```

### 日志查看

#### 应用日志

```bash
# 查看应用日志
tail -f logs/app.log

# 查看特定服务的日志（如果使用 systemd）
sudo journalctl -u postgresql -f
```

#### 数据库日志

```bash
# PostgreSQL 日志
tail -f /opt/homebrew/var/log/postgresql@14.log
# 或
tail -f /usr/local/var/log/postgresql@14.log
```

---

## 功能使用

### 评估准备管理

#### 创建评估目标

1. 登录系统
2. 进入"评估管理" -> "评估目标"
3. 点击"新建评估目标"
4. 填写评估目标信息：
   - 评估目标名称
   - 数据种类
   - 数据规模
   - 数据分布
   - 处理活动
5. 保存

#### 创建评估

1. 进入"评估管理" -> "评估列表"
2. 点击"新建评估"
3. 选择评估目标
4. 填写评估信息：
   - 评估名称
   - 评估编号
   - 评估组长
   - 开始时间
   - 结束时间
5. 保存

#### 配置评估范围

1. 进入评估详情
2. 点击"评估范围"标签
3. 配置评估范围：
   - 选择范围类型
   - 配置范围参数
   - 设置评估边界
4. 保存

#### 管理评估团队

1. 进入评估详情
2. 点击"评估团队"标签
3. 添加团队成员：
   - 选择用户
   - 设置角色（组长/成员/联系人/外部机构）
   - 签署保密协议（如适用）
4. 保存

### 风险评估

#### 执行数据安全管理评估

1. 进入评估详情
2. 点击"风险评估" -> "数据安全管理"
3. 逐项评估：
   - 安全管理制度
   - 安全组织机构
   - 分类分级管理
   - 人员安全管理
   - 合作外包管理
   - 应急与威胁管理
   - 开发运维管理
   - 云数据安全管理
4. 上传证据材料
5. 提交评估结果

#### 执行数据处理活动安全评估

1. 进入"数据处理活动安全评估"
2. 评估各项活动：
   - 数据收集安全
   - 数据存储安全
   - 数据传输安全
   - 数据使用和加工安全
   - 数据提供安全
   - 数据公开安全
   - 数据删除安全
3. 记录评估结果

#### 执行技术检测

1. 进入"技术检测"
2. 添加数据资产
3. 启动资产扫描
4. 查看扫描结果
5. 查看合规性检查结果
6. 查看敏感数据检测结果

### 风险分析

#### 执行风险分析

1. 进入"风险分析"
2. 选择评估项目
3. 配置风险矩阵
4. 执行风险分析
5. 查看分析结果：
   - 总体风险评分
   - 风险等级
   - 风险关联关系
   - 风险趋势

#### 合规差距分析

1. 进入"合规差距分析"
2. 选择标准（如 GB/T 45577-2025）
3. 执行差距分析
4. 查看差距报告
5. 导出差距分析结果

### 风险处置

#### 创建处置建议

1. 进入"风险处置" -> "处置建议"
2. 点击"新建处置建议"
3. 选择风险项
4. 填写处置措施
5. 设置优先级
6. 保存

#### 创建整改任务

1. 进入"风险处置" -> "整改任务"
2. 点击"新建任务"
3. 选择处置建议
4. 分配负责人
5. 设置截止时间
6. 保存

#### 跟踪整改进度

1. 进入整改任务详情
2. 查看任务状态
3. 上传整改证据
4. 提交审核
5. 查看审核结果

### 报告管理

#### 生成评估报告

1. 进入"报告管理"
2. 点击"生成报告"
3. 选择评估项目
4. 选择报告模板
5. 配置报告内容
6. 生成报告
7. 下载报告（Word/PDF）

#### 查看历史报告

1. 进入"报告管理" -> "报告列表"
2. 查看历史报告
3. 对比不同版本
4. 重新生成报告

---

## 维护管理

### 数据备份

#### 定期备份

```bash
# 创建备份脚本
cat > /Users/yue/CursorTest/DataRisk/scripts/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/Users/yue/CursorTest/DataRisk/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# 备份数据库
pg_dump -U datarisk datarisk > $BACKUP_DIR/db_backup_$DATE.sql

# 备份上传文件
tar -czf $BACKUP_DIR/files_backup_$DATE.tar.gz uploads/

echo "备份完成: $BACKUP_DIR"
EOF

chmod +x /Users/yue/CursorTest/DataRisk/scripts/backup.sh
```

#### 自动备份（使用 cron）

```bash
# 编辑 crontab
crontab -e

# 添加每日备份任务（每天凌晨2点）
0 2 * * * /Users/yue/CursorTest/DataRisk/scripts/backup.sh
```

### 性能监控

#### 检查服务性能

```bash
# 检查 PostgreSQL 性能
psql -U datarisk -d datarisk -c "SELECT * FROM pg_stat_activity;"

# 检查 Redis 性能
redis-cli info stats

# 检查系统资源
top
# 或
htop
```

#### 查看慢查询

```bash
# PostgreSQL 慢查询日志
tail -f /opt/homebrew/var/log/postgresql@14.log | grep "duration"
```

### 清理维护

#### 清理临时文件

```bash
make clean
```

#### 清理数据库

```bash
# 清理过期数据（需要根据业务需求编写脚本）
psql -U datarisk -d datarisk -c "DELETE FROM audit_logs WHERE created_at < NOW() - INTERVAL '90 days';"
```

---

## 故障排查

### 服务无法启动

#### PostgreSQL 无法启动

**症状**: `pg_isready` 显示 `no response`

**解决步骤**:

1. **检查服务状态**:
   ```bash
   brew services list | grep postgresql
   ```

2. **尝试修复 Bootstrap 失败**:
   ```bash
   make fix-postgresql
   ```

3. **手动启动**:
   ```bash
   pg_ctl -D /opt/homebrew/var/postgresql@14 start
   ```

4. **查看日志**:
   ```bash
   tail -f /opt/homebrew/var/log/postgresql@14.log
   ```

**详细说明**: 查看 [PostgreSQL 故障排查指南](TROUBLESHOOTING_POSTGRESQL.md)

#### Redis 无法启动

**症状**: `redis-cli ping` 无响应

**解决步骤**:

```bash
# 检查 Redis 状态
brew services list | grep redis

# 启动 Redis
brew services start redis

# 或手动启动
redis-server
```

#### 后端服务无法启动

**症状**: 端口被占用或模块导入错误

**解决步骤**:

```bash
# 检查端口占用
lsof -i :8000

# 检查 Python 依赖
cd shared
pip3 install -r requirements.txt

# 检查环境变量
cat .env
```

### 数据库连接失败

**症状**: `psql: error: connection to server failed`

**解决步骤**:

1. **检查 PostgreSQL 是否运行**:
   ```bash
   pg_isready
   ```

2. **检查连接配置**:
   ```bash
   # 查看 .env 文件
   cat .env | grep DATABASE_URL
   ```

3. **测试连接**:
   ```bash
   psql -U datarisk -d datarisk -c "SELECT 1;"
   ```

### 前端无法访问后端

**症状**: 前端页面显示 API 错误

**解决步骤**:

1. **检查后端服务**:
   ```bash
   curl http://localhost:8000/health
   ```

2. **检查 CORS 配置**:
   - 查看 `backend/api-gateway/main.py` 中的 CORS 配置

3. **检查网络连接**:
   ```bash
   ping localhost
   ```

---

## 常见问题

### Q1: 如何重置管理员密码？

**A**: 
```bash
# 连接数据库
psql -U datarisk -d datarisk

# 更新密码
UPDATE users SET password_hash = '<新密码哈希>' WHERE username = 'admin';
```

### Q2: 如何查看系统版本？

**A**: 
```bash
# 查看 API 版本
curl http://localhost:8000/

# 查看前端版本
cat frontend/package.json | grep version
```

### Q3: 如何添加新的评估模板？

**A**: 
1. 进入"报告管理" -> "报告模板"
2. 点击"新建模板"
3. 上传或编辑模板内容
4. 保存

### Q4: 如何导出评估数据？

**A**: 
1. 进入评估详情
2. 点击"导出"
3. 选择导出格式（Excel/JSON）
4. 下载

### Q5: 如何配置邮件通知？

**A**: 
编辑 `.env` 文件，添加邮件配置：
```env
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=your_email@example.com
SMTP_PASSWORD=your_password
```

### Q6: 如何升级系统？

**A**: 
```bash
# 1. 备份数据
./scripts/backup.sh

# 2. 更新代码
git pull

# 3. 更新依赖
make install

# 4. 运行数据库迁移
make migrate

# 5. 重启服务
make dev-local
```

---

## 快速参考

### 常用命令

```bash
# 环境设置
make setup-local          # 初始化本地环境
make check-services       # 检查服务状态
make init-postgresql      # 初始化 PostgreSQL
make fix-postgresql       # 修复 PostgreSQL 问题

# 依赖管理
make install              # 安装所有依赖
make clean                # 清理临时文件

# 服务管理
make start-postgresql     # 启动 PostgreSQL
make dev-local            # 启动开发环境

# 数据库
make migrate              # 运行数据库迁移
```

### 服务端口

- **API 网关**: 8000
- **评估准备服务**: 8001
- **风险评估服务**: 8002
- **技术检测服务**: 8003
- **风险分析服务**: 8004
- **风险处置服务**: 8005
- **报告服务**: 8006
- **前端**: 3000
- **PostgreSQL**: 5432
- **Redis**: 6379
- **RabbitMQ**: 5672 (消息), 15672 (管理界面)

### 重要文件路径

- **配置文件**: `.env`
- **日志文件**: `logs/app.log`
- **上传文件**: `uploads/`
- **数据库备份**: `backups/`
- **PostgreSQL 数据**: `/opt/homebrew/var/postgresql@14` (Apple Silicon) 或 `/usr/local/var/postgresql@14` (Intel)

---

## 技术支持

### 文档资源

- [架构设计文档](ARCHITECTURE.md)
- [API 接口文档](API.md)
- [部署文档](DEPLOYMENT.md)
- [故障排查指南](TROUBLESHOOTING.md)

### 获取帮助

1. 查看项目文档: `docs/` 目录
2. 查看日志文件: `logs/app.log`
3. 联系技术支持团队

---

## 附录

### A. 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DATABASE_URL | 数据库连接字符串 | postgresql+asyncpg://datarisk:datarisk123@localhost:5432/datarisk |
| REDIS_HOST | Redis 主机 | localhost |
| REDIS_PORT | Redis 端口 | 6379 |
| RABBITMQ_HOST | RabbitMQ 主机 | localhost |
| SECRET_KEY | JWT 密钥 | your-secret-key-change-in-production |

### B. 数据库表结构

主要数据表：
- `users` - 用户表
- `organizations` - 组织表
- `assessments` - 评估表
- `risk_items` - 风险项表
- `data_assets` - 数据资产表
- `reports` - 报告表

### C. API 端点

主要 API 端点：
- `GET /health` - 健康检查
- `POST /api/auth/login` - 用户登录
- `GET /api/assessments` - 获取评估列表
- `POST /api/assessments` - 创建评估
- `GET /api/risk-items` - 获取风险项列表
- `POST /api/reports` - 创建报告

详细 API 文档: [API.md](API.md)

---

**版本**: 1.0.0  
**最后更新**: 2025-01-01







