# 服务安装指南

本指南提供在不同操作系统上安装 PostgreSQL、Redis 和 RabbitMQ 的详细说明。

## macOS 安装

### 方式1: 使用 Homebrew (推荐)

#### 安装 Homebrew

如果您的系统上没有 Homebrew，请先安装：

**标准安装**:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

**如果遇到网络问题（Connection reset by peer）**，使用国内镜像：

```bash
# 使用清华大学镜像
export HOMEBREW_BREW_GIT_REMOTE="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git"
export HOMEBREW_CORE_GIT_REMOTE="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git"
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

安装完成后，按照提示将 Homebrew 添加到 PATH（通常在 `/opt/homebrew/bin` 或 `/usr/local/bin`）。

验证安装：
```bash
brew --version
```

**详细说明**: 请查看 [Homebrew 国内安装指南](INSTALL_HOMEBREW_CN.md)

#### 安装服务

```bash
# 安装 PostgreSQL
brew install postgresql@14

# 安装 Redis
brew install redis

# 安装 RabbitMQ
brew install rabbitmq

# 启动服务
brew services start postgresql@14
brew services start redis
brew services start rabbitmq
```

### 方式2: 使用官方安装包

#### PostgreSQL

1. 访问: https://www.postgresql.org/download/macosx/
2. 下载 PostgreSQL 14 安装包
3. 运行安装程序
4. 记住安装时设置的密码（用于 postgres 用户）

启动服务：
```bash
# 使用 LaunchAgent (如果使用官方安装包)
pg_ctl -D /usr/local/var/postgres start

# 或添加到启动项
launchctl load ~/Library/LaunchAgents/homebrew.mxcl.postgresql.plist
```

#### Redis

1. 访问: https://redis.io/download
2. 下载源码并编译：
```bash
wget https://download.redis.io/redis-stable.tar.gz
tar xvzf redis-stable.tar.gz
cd redis-stable
make
sudo make install
```

启动服务：
```bash
redis-server
```

#### RabbitMQ

1. 访问: https://www.rabbitmq.com/download.html
2. 下载 macOS 安装包或使用 Erlang 和 RabbitMQ 的 Homebrew 安装（推荐）

## Linux 安装

### Ubuntu/Debian

```bash
# 更新包列表
sudo apt-get update

# 安装 PostgreSQL
sudo apt-get install postgresql-14 postgresql-contrib

# 安装 Redis
sudo apt-get install redis-server

# 安装 RabbitMQ
sudo apt-get install rabbitmq-server

# 启动服务
sudo systemctl start postgresql
sudo systemctl start redis-server
sudo systemctl start rabbitmq-server

# 设置开机自启
sudo systemctl enable postgresql
sudo systemctl enable redis-server
sudo systemctl enable rabbitmq-server
```

### CentOS/RHEL

```bash
# 安装 PostgreSQL
sudo yum install postgresql14-server postgresql14

# 初始化数据库
sudo /usr/pgsql-14/bin/postgresql-14-setup initdb

# 启动服务
sudo systemctl start postgresql-14
sudo systemctl enable postgresql-14

# 安装 Redis
sudo yum install redis

# 启动 Redis
sudo systemctl start redis
sudo systemctl enable redis

# 安装 RabbitMQ (需要添加 EPEL 仓库)
sudo yum install epel-release
sudo yum install rabbitmq-server

# 启动 RabbitMQ
sudo systemctl start rabbitmq-server
sudo systemctl enable rabbitmq-server
```

### 验证安装

```bash
# 检查 PostgreSQL
psql --version
pg_isready

# 检查 Redis
redis-cli --version
redis-cli ping  # 应该返回 PONG

# 检查 RabbitMQ
rabbitmqctl version
rabbitmqctl status
```

## 配置说明

### PostgreSQL 配置

创建数据库用户和数据库：

```bash
# 切换到 postgres 用户
sudo -u postgres psql

# 在 PostgreSQL 中执行
CREATE USER datarisk WITH PASSWORD 'datarisk123';
CREATE DATABASE datarisk OWNER datarisk;
GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;
\q
```

### Redis 配置

Redis 默认配置通常已经足够。如果需要修改配置：

```bash
# 编辑配置文件
sudo nano /etc/redis/redis.conf  # Linux
# 或
nano /usr/local/etc/redis.conf  # macOS (Homebrew)

# 重启服务
sudo systemctl restart redis  # Linux
# 或
brew services restart redis  # macOS
```

### RabbitMQ 配置

启用管理界面：

```bash
rabbitmq-plugins enable rabbitmq_management
```

访问管理界面: http://localhost:15672
- 默认用户名: guest
- 默认密码: guest

创建用户：

```bash
rabbitmqctl add_user datarisk datarisk123
rabbitmqctl set_user_tags datarisk administrator
rabbitmqctl set_permissions -p / datarisk ".*" ".*" ".*"
```

## 服务管理

### macOS (Homebrew)

```bash
# 启动服务
brew services start postgresql@14
brew services start redis
brew services start rabbitmq

# 停止服务
brew services stop postgresql@14
brew services stop redis
brew services stop rabbitmq

# 查看服务状态
brew services list
```

### Linux (systemd)

```bash
# 启动服务
sudo systemctl start postgresql
sudo systemctl start redis
sudo systemctl start rabbitmq-server

# 停止服务
sudo systemctl stop postgresql
sudo systemctl stop redis
sudo systemctl stop rabbitmq-server

# 查看服务状态
sudo systemctl status postgresql
sudo systemctl status redis
sudo systemctl status rabbitmq-server

# 设置开机自启
sudo systemctl enable postgresql
sudo systemctl enable redis
sudo systemctl enable rabbitmq-server
```

## 故障排查

### PostgreSQL 无法启动

1. 检查日志：
   ```bash
   # macOS
   tail -f /usr/local/var/log/postgres.log
   
   # Linux
   sudo journalctl -u postgresql -f
   ```

2. 检查端口占用：
   ```bash
   lsof -i :5432
   ```

3. 检查数据目录权限：
   ```bash
   ls -la /usr/local/var/postgres  # macOS
   ls -la /var/lib/postgresql/14/main  # Linux
   ```

### Redis 无法启动

1. 检查配置文件：
   ```bash
   redis-server --test-memory 1
   ```

2. 检查端口占用：
   ```bash
   lsof -i :6379
   ```

3. 查看日志：
   ```bash
   tail -f /var/log/redis/redis-server.log  # Linux
   ```

### RabbitMQ 无法启动

1. 检查 Erlang 版本（RabbitMQ 需要 Erlang）：
   ```bash
   erl -version
   ```

2. 查看日志：
   ```bash
   sudo tail -f /var/log/rabbitmq/rabbit@hostname.log
   ```

3. 重置 RabbitMQ（谨慎使用）：
   ```bash
   sudo rabbitmqctl stop_app
   sudo rabbitmqctl reset
   sudo rabbitmqctl start_app
   ```

## 下一步

安装完所有服务后，运行：

```bash
./scripts/setup-local.sh
```

这将自动初始化数据库和检查服务状态。

