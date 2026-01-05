# 故障排查指南

## Docker 相关问题

### 问题: `docker: command not found`

**原因**: Docker 未安装或不在系统 PATH 中。

**解决方案**:

#### 方式1: 安装 Docker Desktop (推荐，适用于 macOS/Windows)

1. 下载 Docker Desktop:
   - macOS: https://www.docker.com/products/docker-desktop
   - Windows: https://www.docker.com/products/docker-desktop

2. 安装并启动 Docker Desktop

3. 等待 Docker 启动完成（系统托盘图标显示运行中）

4. 验证安装:
   ```bash
   docker --version
   docker ps
   ```

5. 如果命令仍然找不到，可能需要：
   - 重启终端
   - 检查 PATH 环境变量
   - 重启计算机（macOS/Windows）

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

# 验证
docker --version
sudo docker ps
```

#### 方式3: 使用 Homebrew (macOS)

```bash
brew install --cask docker
# 然后启动 Docker Desktop 应用
```

#### 检查安装状态

运行检查脚本:
```bash
cd /Users/yue/CursorTest/DataRisk
./scripts/check-docker.sh
# 或
make check-docker
```

### 问题: Docker 服务未运行

**症状**: `Cannot connect to the Docker daemon`

**解决方案**:

1. **macOS/Windows**: 启动 Docker Desktop 应用

2. **Linux**: 启动 Docker 服务
   ```bash
   sudo systemctl start docker
   sudo systemctl enable docker  # 设置开机自启
   ```

3. 验证 Docker 运行:
   ```bash
   docker ps
   ```

## Docker Compose 相关问题

### 问题: `docker-compose: command not found`

**原因**: 系统未安装 Docker Compose 或使用的是 Docker Desktop 的新版本。

**解决方案**:

#### 方案1: 使用 Docker Desktop (推荐)

Docker Desktop 内置了 `docker compose` 命令（注意：没有连字符）。

1. 下载并安装 Docker Desktop:
   - macOS: https://www.docker.com/products/docker-desktop
   - Windows: https://www.docker.com/products/docker-desktop
   - Linux: 按照官方文档安装

2. 启动 Docker Desktop

3. 验证安装:
   ```bash
   docker compose version
   ```

4. 使用命令:
   ```bash
   cd /Users/yue/CursorTest/DataRisk
   docker compose up -d
   ```

#### 方案2: 独立安装 docker-compose

**Linux**:
```bash
# 下载最新版本
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# 添加执行权限
sudo chmod +x /usr/local/bin/docker-compose

# 验证安装
docker-compose --version
```

**macOS (使用 Homebrew)**:
```bash
brew install docker-compose
docker-compose --version
```

**macOS (手动安装)**:
```bash
# 下载
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-Darwin-x86_64" -o /usr/local/bin/docker-compose

# 添加执行权限
sudo chmod +x /usr/local/bin/docker-compose

# 验证
docker-compose --version
```

#### 方案3: 使用 Makefile (自动检测)

Makefile 会自动检测并使用正确的命令:

```bash
cd /Users/yue/CursorTest/DataRisk
make docker-up
```

#### 检查脚本

运行检查脚本查看当前环境:

```bash
cd /Users/yue/CursorTest/DataRisk
./scripts/check-docker-compose.sh
```

### 问题: Docker 服务无法启动

**检查步骤**:

1. 首先检查 Docker 是否安装:
   ```bash
   docker --version
   # 如果显示 "command not found"，请先安装 Docker（见上方说明）
   ```

2. 检查 Docker 是否运行:
   ```bash
   docker ps
   ```

3. 如果 Docker 未运行:
   - **macOS/Windows**: 启动 Docker Desktop 应用，等待启动完成
   - **Linux**: 
     ```bash
     sudo systemctl start docker
     sudo systemctl status docker
     ```

4. 检查 Docker Compose 文件:
   ```bash
   cd /Users/yue/CursorTest/DataRisk
   docker compose config
   # 或
   docker-compose config
   ```

5. 查看 Docker 日志（如果启动失败）:
   - **macOS**: 查看 Docker Desktop 应用日志
   - **Linux**: `sudo journalctl -u docker`

## 数据库连接问题

### 问题: 无法连接到 PostgreSQL

**检查步骤**:

1. 检查容器是否运行:
   ```bash
   docker ps | grep postgres
   ```

2. 检查端口是否被占用:
   ```bash
   lsof -i :5432
   ```

3. 查看容器日志:
   ```bash
   cd /Users/yue/CursorTest/DataRisk
   docker compose logs postgres
   # 或
   docker-compose logs postgres
   ```

4. 检查环境变量配置:
   ```bash
   cat /Users/yue/CursorTest/DataRisk/.env
   ```

## 端口占用问题

### 问题: 端口已被占用

**解决方案**:

1. 查找占用端口的进程:
   ```bash
   # 检查 5432 (PostgreSQL)
   lsof -i :5432
   
   # 检查 6379 (Redis)
   lsof -i :6379
   
   # 检查 8000 (API Gateway)
   lsof -i :8000
   ```

2. 停止占用端口的进程或修改 docker-compose.yml 中的端口映射

## Python 依赖问题

### 问题: 模块导入错误

**解决方案**:

1. 确保在正确的虚拟环境中:
   ```bash
   cd /Users/yue/CursorTest/DataRisk/shared
   pip install -r requirements.txt
   ```

2. 检查 Python 版本:
   ```bash
   python --version  # 应该是 3.10+
   ```

3. 重新安装依赖:
   ```bash
   cd /Users/yue/CursorTest/DataRisk/shared
   pip install --upgrade -r requirements.txt
   ```

## 前端依赖问题

### 问题: npm install 失败

**解决方案**:

1. 清除缓存:
   ```bash
   cd /Users/yue/CursorTest/DataRisk/frontend
   rm -rf node_modules package-lock.json
   npm cache clean --force
   ```

2. 重新安装:
   ```bash
   npm install
   ```

3. 使用国内镜像 (如果网络问题):
   ```bash
   npm install --registry=https://registry.npmmirror.com
   ```

## 权限问题

### 问题: 权限被拒绝

**解决方案**:

1. 检查文件权限:
   ```bash
   ls -l /Users/yue/CursorTest/DataRisk/scripts/check-docker-compose.sh
   ```

2. 添加执行权限:
   ```bash
   chmod +x /Users/yue/CursorTest/DataRisk/scripts/check-docker-compose.sh
   ```

## 获取帮助

如果以上方案都无法解决问题，请:

1. 查看详细日志:
   ```bash
   cd /Users/yue/CursorTest/DataRisk
   docker compose logs
   # 或
   docker-compose logs
   ```

2. 检查系统信息:
   ```bash
   docker --version
   docker compose version  # 或 docker-compose --version
   python --version
   node --version
   ```

3. 联系项目维护团队

