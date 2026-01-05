# 本地环境设置指南

本指南将帮助您在本地环境中设置和运行数据安全风险评估管理平台，**无需 Docker**。

## 1. 系统要求

### 1.1 操作系统

- macOS 10.15+
- Linux (Ubuntu 20.04+ / CentOS 7+)

### 1.2 必需软件

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+
- RabbitMQ 3.9+ (可选，用于异步任务)

## 2. 安装依赖服务

### 2.1 安装 PostgreSQL

#### macOS

**方式1: 使用 Homebrew (推荐)**

如果未安装 Homebrew，请先安装：
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

然后安装 PostgreSQL：
```bash
# 安装 PostgreSQL
brew install postgresql@14

# 启动 PostgreSQL 服务
brew services start postgresql@14

# 验证安装
psql --version
```

**方式2: 使用官方安装包**

1. 访问: https://www.postgresql.org/download/macosx/
2. 下载并安装 PostgreSQL 14
3. 启动服务（见安装程序说明）

**详细说明**: 请查看 [服务安装指南](INSTALL_SERVICES.md)

#### Linux (Ubuntu/Debian)

```bash
# 安装 PostgreSQL
sudo apt-get update
sudo apt-get install postgresql-14 postgresql-contrib

# 启动服务
sudo systemctl start postgresql
sudo systemctl enable postgresql

# 验证安装
psql --version
```

#### Linux (CentOS/RHEL)

```bash
# 安装 PostgreSQL
sudo yum install postgresql14-server postgresql14

# 初始化数据库
sudo /usr/pgsql-14/bin/postgresql-14-setup initdb

# 启动服务
sudo systemctl start postgresql-14
sudo systemctl enable postgresql-14

# 验证安装
psql --version
```

### 2.2 安装 Redis

#### macOS

**方式1: 使用 Homebrew (推荐)**

```bash
# 安装 Redis
brew install redis

# 启动 Redis 服务
brew services start redis

# 验证安装
redis-cli ping
# 应该返回: PONG
```

**方式2: 从源码编译**

```bash
wget https://download.redis.io/redis-stable.tar.gz
tar xvzf redis-stable.tar.gz
cd redis-stable
make
sudo make install
redis-server
```

**详细说明**: 请查看 [服务安装指南](INSTALL_SERVICES.md)

#### Linux (Ubuntu/Debian)

```bash
# 安装 Redis
sudo apt-get install redis-server

# 启动服务
sudo systemctl start redis-server
sudo systemctl enable redis-server

# 验证安装
redis-cli ping
```

#### Linux (CentOS/RHEL)

```bash
# 安装 Redis
sudo yum install redis

# 启动服务
sudo systemctl start redis
sudo systemctl enable redis

# 验证安装
redis-cli ping
```

### 2.3 安装 RabbitMQ (可选)

#### macOS

**方式1: 使用 Homebrew (推荐)**

```bash
# 安装 RabbitMQ
brew install rabbitmq

# 启动 RabbitMQ 服务
brew services start rabbitmq

# 验证安装
rabbitmqctl status
```

**方式2: 使用官方安装包**

访问: https://www.rabbitmq.com/download.html

**注意**: RabbitMQ 是可选的，如果不需要异步任务功能可以跳过。

**详细说明**: 请查看 [服务安装指南](INSTALL_SERVICES.md)

#### Linux

请参考 RabbitMQ 官方文档: https://www.rabbitmq.com/download.html

## 3. 初始化项目

### 3.1 运行自动设置脚本

```bash
./scripts/setup-local.sh
```

这个脚本会：
- 检查所有必需服务是否安装
- 创建 PostgreSQL 数据库和用户
- 检查服务运行状态

### 3.2 手动初始化数据库（如果自动脚本失败）

```bash
# 连接到 PostgreSQL
psql -U postgres

# 在 PostgreSQL 中执行以下命令
CREATE USER datarisk WITH PASSWORD 'datarisk123';
CREATE DATABASE datarisk OWNER datarisk;
GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;
\q
```

### 3.3 安装 Python 依赖

**推荐使用虚拟环境**:

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # macOS/Linux

# 安装依赖
cd shared
pip install -r requirements.txt
# 如果 pip 不可用，使用:
# pip3 install -r requirements.txt
# 或: python3 -m pip install -r requirements.txt
```

**不使用虚拟环境**:

```bash
cd shared
pip3 install -r requirements.txt
# 或
python3 -m pip install -r requirements.txt
```

**如果遇到 `pip: command not found`**: 查看 [Python 安装指南](INSTALL_PYTHON.md)

**推荐使用虚拟环境**:

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3.4 安装前端依赖

```bash
cd frontend
npm install
```

## 4. 配置环境变量

### 4.1 创建 .env 文件

```bash
cd /Users/yue/CursorTest/DataRisk
cp .env.example .env
```

### 4.2 编辑 .env 文件

确保以下配置正确：

```env
# 数据库配置
DATABASE_URL=postgresql+asyncpg://datarisk:datarisk123@localhost:5432/datarisk

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379

# RabbitMQ配置
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USER=datarisk
RABBITMQ_PASSWORD=datarisk123
```

## 5. 启动服务

### 5.1 检查服务状态

```bash
make check-services
```

### 5.2 启动开发环境

```bash
make dev-local
```

这将启动：
- 所有后端微服务（端口 8000-8006）
- 前端开发服务器（端口 3000）

### 5.3 手动启动服务（可选）

如果需要单独启动服务：

```bash
# 启动 API 网关
cd backend/api-gateway
uvicorn main:app --reload --port 8000

# 启动评估准备服务
cd ../assessment-prep
uvicorn main:app --reload --port 8001

# ... 其他服务类似

# 启动前端
cd ../../frontend
npm run dev
```

## 6. 验证安装

### 6.1 检查后端服务

```bash
# 检查 API 网关
curl http://localhost:8000/health
# 应该返回: {"status":"healthy"}
```

### 6.2 检查前端

打开浏览器访问: http://localhost:3000

### 6.3 检查数据库连接

```bash
psql -U datarisk -d datarisk -c "SELECT 1;"
```

## 7. 常见问题

### 7.1 PostgreSQL 连接失败

**问题**: `psql: error: connection to server failed`

**解决方案**:
1. 检查 PostgreSQL 是否运行:
   ```bash
   # macOS
   brew services list | grep postgresql
   pg_isready
   
   # Linux
   sudo systemctl status postgresql
   ```

2. 启动 PostgreSQL:
   ```bash
   # macOS
   brew services start postgresql@14
   
   # Linux
   sudo systemctl start postgresql
   ```

### 7.1.1 PostgreSQL Bootstrap 失败 (macOS)

**问题**: `Bootstrap failed: 5: Input/output error`

**解决方案**:
```bash
# 1. 停止服务
brew services stop postgresql@14

# 2. 清理 LaunchAgent
launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist 2>/dev/null || true
rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist

# 3. 重新启动
brew services start postgresql@14
```

**如果仍然失败，手动启动**:
```bash
# 查找数据目录
brew info postgresql@14

# 手动启动（Apple Silicon）
pg_ctl -D /opt/homebrew/var/postgresql@14 start

# 手动启动（Intel）
pg_ctl -D /usr/local/var/postgresql@14 start
```

**详细说明**: 查看 [PostgreSQL 故障排查指南](TROUBLESHOOTING_POSTGRESQL.md)

### 7.2 Redis 连接失败

**问题**: `redis-cli: command not found` 或连接失败

**解决方案**:
1. 检查 Redis 是否运行:
   ```bash
   redis-cli ping
   ```

2. 启动 Redis:
   ```bash
   # macOS
   brew services start redis
   
   # Linux
   sudo systemctl start redis
   ```

### 7.3 端口被占用

**问题**: `Address already in use`

**解决方案**:
1. 查找占用端口的进程:
   ```bash
   lsof -i :8000  # 检查 API 网关端口
   lsof -i :5432  # 检查 PostgreSQL 端口
   ```

2. 停止占用端口的进程或修改配置文件中的端口

### 7.4 Python 和 pip 相关问题

**问题**: `pip: command not found`

**解决方案**:
1. 使用 `pip3` 代替 `pip`:
   ```bash
   pip3 install -r requirements.txt
   ```

2. 使用 `python3 -m pip`:
   ```bash
   python3 -m pip install -r requirements.txt
   ```

3. 安装 pip:
   ```bash
   python3 -m ensurepip --upgrade
   ```

**问题**: `ModuleNotFoundError`

**解决方案**:
1. 确保在虚拟环境中（如果使用了虚拟环境）
2. 重新安装依赖:
   ```bash
   cd shared
   pip3 install --upgrade -r requirements.txt
   # 或
   python3 -m pip install --upgrade -r requirements.txt
   ```

**问题**: Python 版本过低

**解决方案**:
- 需要 Python 3.10+
- 查看 [Python 安装指南](INSTALL_PYTHON.md) 安装正确版本

## 8. 服务管理

### 8.1 启动服务

```bash
# PostgreSQL
# macOS:
brew services start postgresql@14
# Linux:
sudo systemctl start postgresql

# Redis
# macOS:
brew services start redis
# Linux:
sudo systemctl start redis

# RabbitMQ
# macOS:
brew services start rabbitmq
# Linux:
sudo systemctl start rabbitmq-server
```

### 8.2 停止服务

```bash
# PostgreSQL
# macOS:
brew services stop postgresql@14
# Linux:
sudo systemctl stop postgresql

# Redis
# macOS:
brew services stop redis
# Linux:
sudo systemctl stop redis

# RabbitMQ
# macOS:
brew services stop rabbitmq
# Linux:
sudo systemctl stop rabbitmq-server
```

### 8.3 查看服务状态

```bash
# macOS
brew services list

# Linux
sudo systemctl status postgresql
sudo systemctl status redis
sudo systemctl status rabbitmq-server
```

## 9. 数据库迁移

```bash
make migrate
```

## 10. 清理和重置

### 10.1 清理 Python 缓存

```bash
make clean
```

### 10.2 重置数据库

```bash
# 删除数据库
psql -U postgres -c "DROP DATABASE IF EXISTS datarisk;"

# 重新创建
psql -U postgres -c "CREATE DATABASE datarisk OWNER datarisk;"

# 运行迁移
make migrate
```

## 11. 性能优化建议

1. **PostgreSQL 配置**: 根据系统资源调整 `postgresql.conf`
2. **Redis 配置**: 根据内存情况调整 Redis 配置
3. **连接池**: 在配置文件中调整数据库连接池大小

## 12. 下一步

- 查看 [API 文档](API.md) 了解 API 接口
- 查看 [架构文档](ARCHITECTURE.md) 了解系统架构
- 查看 [故障排查](TROUBLESHOOTING.md) 解决其他问题

