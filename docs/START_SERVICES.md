# 启动服务指南

## 快速启动所有服务

```bash
make dev-local
```

这会自动启动所有必需的服务。

## 单独启动服务

### 启动 system-config 服务（验证码和用户管理）

```bash
make start-system-config
```

或直接运行：

```bash
./scripts/start-system-config.sh
```

或手动启动：

```bash
cd backend/system-config
uvicorn main:app --reload --port 8007
```

### 启动其他服务

```bash
# API 网关（端口 8000）
cd backend/api-gateway
uvicorn main:app --reload --port 8000

# 评估准备服务（端口 8001）
cd backend/assessment-prep
uvicorn main:app --reload --port 8001

# 风险评估服务（端口 8002）
cd backend/risk-assessment
uvicorn main:app --reload --port 8002

# 技术检测服务（端口 8003）
cd backend/tech-detection
uvicorn main:app --reload --port 8003

# 风险分析服务（端口 8004）
cd backend/risk-analysis
uvicorn main:app --reload --port 8004

# 风险处置服务（端口 8005）
cd backend/risk-disposal
uvicorn main:app --reload --port 8005

# 报告服务（端口 8006）
cd backend/report
uvicorn main:app --reload --port 8006

# 系统配置服务（端口 8007）
cd backend/system-config
uvicorn main:app --reload --port 8007
```

## 检查服务状态

### 检查端口是否被占用

```bash
# macOS/Linux
lsof -i :8007

# 或使用 netstat
netstat -an | grep 8007
```

### 测试服务是否运行

```bash
# 测试 system-config 服务
curl http://localhost:8007/health

# 测试 API 网关
curl http://localhost:8000/health

# 测试验证码接口
curl http://localhost:8000/api/auth/captcha -o captcha.png
```

## 服务端口列表

| 服务 | 端口 | 说明 |
|------|------|------|
| API Gateway | 8000 | API 网关 |
| Assessment Prep | 8001 | 评估准备服务 |
| Risk Assessment | 8002 | 风险评估服务 |
| Tech Detection | 8003 | 技术检测服务 |
| Risk Analysis | 8004 | 风险分析服务 |
| Risk Disposal | 8005 | 风险处置服务 |
| Report | 8006 | 报告服务 |
| System Config | 8007 | 系统配置服务（验证码、用户管理） |

## 常见问题

### 问题1: 端口已被占用

**错误**: `Address already in use`

**解决**:
```bash
# 查找占用端口的进程
lsof -i :8007

# 杀死进程
kill -9 <PID>
```

### 问题2: 服务启动失败

**检查**:
1. 查看服务日志
2. 检查依赖是否安装
3. 检查数据库连接

**查看日志**:
```bash
# system-config 服务日志
tail -f /tmp/system-config.log

# 或查看服务输出
cd backend/system-config
uvicorn main:app --reload --port 8007
```

### 问题3: 验证码加载失败

如果验证码加载失败，确保：
1. system-config 服务正在运行（端口 8007）
2. Pillow 已安装：`pip3 install Pillow`
3. API 网关正在运行（端口 8000）

详见：[修复验证码加载失败](FIX_CAPTCHA.md)

## 停止服务

### 停止所有服务

```bash
# 查找所有 uvicorn 进程
ps aux | grep uvicorn

# 停止所有 uvicorn 进程
pkill -f uvicorn
```

### 停止特定服务

```bash
# 查找占用端口的进程
lsof -i :8007

# 停止进程
kill -9 <PID>
```

## 相关文档

- [操作手册](OPERATION_MANUAL.md)
- [修复验证码加载失败](FIX_CAPTCHA.md)
- [系统配置模块](SYSTEM_CONFIG.md)







