# 解决 503 服务不可用错误

## 问题描述

前端加载数据时出现 503 错误，表示后端服务不可用。

## 可能的原因

1. **后端服务未运行**
   - `assessment-prep` 服务（端口 8001）未启动
   - API Gateway（端口 8000）无法连接到后端服务

2. **服务启动顺序问题**
   - 需要先启动后端服务，再启动 API Gateway

3. **端口冲突**
   - 端口被其他程序占用

## 解决步骤

### 步骤1: 检查服务状态

```bash
# 检查 API Gateway (8000)
curl http://localhost:8000/health

# 检查 assessment-prep 服务 (8001)
curl http://localhost:8001/assessments

# 检查所有服务端口
lsof -i :8000
lsof -i :8001
lsof -i :8002
lsof -i :8003
lsof -i :8004
lsof -i :8005
lsof -i :8006
lsof -i :8007
```

### 步骤2: 启动所有服务

**方法1: 使用 Makefile（推荐）**

```bash
# 启动所有服务
make start-services

# 或启动完整开发环境
make dev-local
```

**方法2: 手动启动**

```bash
# 1. 启动 assessment-prep 服务
cd backend/assessment-prep
uvicorn main:app --reload --port 8001 &

# 2. 启动其他服务...
# 3. 最后启动 API Gateway
cd backend/api-gateway
uvicorn main:app --reload --port 8000 &
```

### 步骤3: 验证服务连接

```bash
# 测试 API Gateway
curl http://localhost:8000/health

# 测试评估列表（通过 API Gateway）
curl http://localhost:8000/api/assessment-prep/assessments

# 测试评估列表（直接访问服务）
curl http://localhost:8001/assessments
```

### 步骤4: 检查日志

如果服务已启动但仍报错，检查日志：

```bash
# 查看 API Gateway 日志
# 如果使用 make dev-local，日志在终端输出

# 检查服务进程
ps aux | grep uvicorn
```

## 常见错误

### 错误1: Connection refused

**原因**: 后端服务未启动

**解决**: 启动对应的后端服务

### 错误2: Timeout

**原因**: 服务启动但响应慢

**解决**: 
- 检查数据库连接
- 检查服务负载
- 增加超时时间

### 错误3: 路由不匹配

**原因**: API Gateway 路由配置错误

**解决**: 检查 `backend/api-gateway/main.py` 中的路由配置

## 快速诊断脚本

创建一个测试脚本 `test-services.sh`:

```bash
#!/bin/bash

echo "检查服务状态..."
echo ""

services=(
  "8000:API Gateway"
  "8001:Assessment Prep"
  "8002:Risk Assessment"
  "8003:Tech Detection"
  "8004:Risk Analysis"
  "8005:Risk Disposal"
  "8006:Report"
  "8007:System Config"
)

for service in "${services[@]}"; do
  port="${service%%:*}"
  name="${service##*:}"
  if curl -s "http://localhost:$port/health" > /dev/null 2>&1; then
    echo "✓ $name (端口 $port) - 运行中"
  else
    echo "✗ $name (端口 $port) - 未运行"
  fi
done
```

运行：
```bash
chmod +x test-services.sh
./test-services.sh
```

## 预防措施

1. **使用启动脚本**: 使用 `make start-services` 或 `make dev-local` 确保所有服务按正确顺序启动

2. **健康检查**: 在启动前端前，确保所有后端服务都响应健康检查

3. **监控日志**: 启动服务后检查日志，确保没有错误

## 相关文档

- [启动服务指南](START_SERVICES.md)
- [操作手册](OPERATION_MANUAL.md)







