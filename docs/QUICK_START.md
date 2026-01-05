# 快速开始指南

## 5分钟快速启动

### 前提条件

- macOS 或 Linux 系统
- 已安装 Homebrew (macOS) 或包管理器 (Linux)

### 步骤1: 安装服务（约2分钟）

```bash
# macOS
brew install postgresql@14 redis python@3.11 node

# Linux
sudo apt-get install postgresql-14 redis-server python3 python3-pip nodejs npm
```

### 步骤2: 初始化数据库（约1分钟）

```bash
cd /Users/yue/CursorTest/DataRisk
make init-postgresql
./scripts/setup-local.sh
```

### 步骤3: 安装依赖（约2分钟）

```bash
make install
```

### 步骤4: 初始化测试数据（约1分钟）

```bash
# 初始化基础数据（用户、组织）
make init-test-data

# 初始化完整测试数据（评估、风险、资产、报告等）
make init-full-test-data
```

**默认登录账号:**
- 管理员: `admin` / `admin123`
- 普通用户: `zhangsan` / `12345678`

### 步骤5: 启动系统

```bash
# 启动所有后端服务
make start-all-backend

# 或启动单个服务
make start-services  # 启动 API 网关和 system-config
```

### 步骤6: 启动前端

```bash
cd frontend
npm install  # 首次运行需要安装依赖
npm run dev
```

### 访问系统

打开浏览器访问: http://localhost:3000

**如果页面没有数据，请检查:**
1. 是否已运行 `make init-full-test-data` 初始化测试数据
2. 所有后端服务是否正常运行: `make check-services`
3. 浏览器控制台是否有错误信息

---

## 常见问题快速解决

### PostgreSQL 启动失败

```bash
make fix-postgresql
```

### pip 命令不存在

```bash
pip3 install -r shared/requirements.txt
# 或
python3 -m pip install -r shared/requirements.txt
```

### 端口被占用

```bash
# 查找占用端口的进程
lsof -i :8000
# 停止进程或修改配置
```

### 页面没有显示测试数据

```bash
# 1. 检查测试数据是否存在
python3 scripts/check-test-data.py

# 2. 如果数据不存在，重新初始化
make init-test-data        # 基础数据
make init-full-test-data   # 完整数据

# 3. 检查服务是否正常运行
make check-services

# 4. 重启相关服务
make restart-report        # 重启报告服务
make restart-risk-analysis # 重启风险分析服务
```

---

## 下一步

- 查看 [完整操作手册](OPERATION_MANUAL.md)
- 查看 [API 文档](API.md)
- 查看 [故障排查指南](TROUBLESHOOTING.md)



