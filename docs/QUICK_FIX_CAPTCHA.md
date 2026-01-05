# 快速修复验证码问题

## 问题：验证码加载失败

如果遇到验证码加载失败，通常是服务未启动导致的。

## 快速解决方案

### 方法1: 一键启动所有服务（推荐）

```bash
make start-services
```

这会自动启动：
- system-config 服务（端口 8007）
- API 网关（端口 8000）

### 方法2: 手动启动服务

#### 启动 system-config 服务

```bash
cd /Users/yue/CursorTest/DataRisk/backend/system-config
python3 -m uvicorn main:app --reload --port 8007
```

#### 启动 API 网关（新终端）

```bash
cd /Users/yue/CursorTest/DataRisk/backend/api-gateway
python3 -m uvicorn main:app --reload --port 8000
```

### 方法3: 使用开发环境启动（启动所有服务）

```bash
make dev-local
```

这会启动所有后端服务和前端。

## 验证服务

启动后，验证服务是否正常：

```bash
# 检查 system-config
curl http://localhost:8007/health

# 检查 API 网关
curl http://localhost:8000/health

# 测试验证码
curl http://localhost:8000/api/auth/captcha -o /tmp/captcha.png
open /tmp/captcha.png
```

## 常见问题

### 问题1: uvicorn 未找到

**解决**:
```bash
pip3 install uvicorn[standard]
# 或
cd shared && pip3 install -r requirements.txt
```

### 问题2: 端口被占用

**解决**:
```bash
# 查找占用端口的进程
lsof -i :8000
lsof -i :8007

# 停止进程
kill -9 <PID>
```

### 问题3: 依赖未安装

**解决**:
```bash
# 安装共享依赖
cd shared
pip3 install -r requirements.txt

# 安装 system-config 依赖
cd ../backend/system-config
pip3 install -r requirements.txt

# 安装 API 网关依赖
cd ../api-gateway
pip3 install -r requirements.txt
```

### 问题4: 服务启动但无响应

**查看日志**:
```bash
# system-config 日志
tail -f /tmp/system-config.log

# API 网关日志
tail -f /tmp/api-gateway.log
```

## 完整启动流程

```bash
# 1. 安装依赖（如果未安装）
cd /Users/yue/CursorTest/DataRisk
make install

# 2. 启动服务
make start-services

# 3. 验证服务
make test-captcha

# 4. 启动前端（如果需要）
cd frontend
npm run dev
```

## 相关文档

- [启动服务指南](START_SERVICES.md)
- [修复验证码加载失败](FIX_CAPTCHA.md)
- [系统配置模块](SYSTEM_CONFIG.md)







