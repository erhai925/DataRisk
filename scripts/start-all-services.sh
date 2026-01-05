#!/bin/bash
# 启动所有必需的服务

PROJECT_ROOT="/Users/yue/CursorTest/DataRisk"

echo "=========================================="
echo "启动所有必需服务"
echo "=========================================="
echo ""

# 检查 PostgreSQL 和 Redis
echo "1. 检查基础服务..."
if ! pg_isready &> /dev/null; then
    echo "⚠ PostgreSQL 未运行，尝试启动..."
    make start-postgresql || echo "请手动启动 PostgreSQL"
fi

if ! redis-cli ping &> /dev/null; then
    echo "⚠ Redis 未运行，尝试启动..."
    brew services start redis 2>/dev/null || echo "请手动启动 Redis"
fi

echo ""

# 启动 system-config 服务
echo "2. 启动 system-config 服务（端口 8007）..."
if lsof -Pi :8007 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "✓ system-config 服务已在运行"
else
    cd "$PROJECT_ROOT/backend/system-config"
    if command -v uvicorn &> /dev/null; then
        uvicorn main:app --reload --port 8007 > /tmp/system-config.log 2>&1 &
    elif python3 -m uvicorn --version &> /dev/null 2>&1; then
        python3 -m uvicorn main:app --reload --port 8007 > /tmp/system-config.log 2>&1 &
    else
        echo "✗ uvicorn 未找到，请先安装: pip3 install uvicorn[standard]"
        exit 1
    fi
    sleep 2
    if lsof -Pi :8007 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "✓ system-config 服务启动成功"
    else
        echo "✗ system-config 服务启动失败，查看日志: tail -f /tmp/system-config.log"
    fi
fi

echo ""

# 启动 API 网关
echo "3. 启动 API 网关（端口 8000）..."
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "✓ API 网关已在运行"
else
    cd "$PROJECT_ROOT/backend/api-gateway"
    if command -v uvicorn &> /dev/null; then
        uvicorn main:app --reload --port 8000 > /tmp/api-gateway.log 2>&1 &
    elif python3 -m uvicorn --version &> /dev/null 2>&1; then
        python3 -m uvicorn main:app --reload --port 8000 > /tmp/api-gateway.log 2>&1 &
    else
        echo "✗ uvicorn 未找到，请先安装: pip3 install uvicorn[standard]"
        exit 1
    fi
    sleep 2
    if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "✓ API 网关启动成功"
    else
        echo "✗ API 网关启动失败，查看日志: tail -f /tmp/api-gateway.log"
    fi
fi

echo ""

# 验证服务
echo "4. 验证服务..."
sleep 1

if curl -s http://localhost:8007/health > /dev/null 2>&1; then
    echo "✓ system-config 服务响应正常"
else
    echo "✗ system-config 服务无响应"
fi

if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✓ API 网关响应正常"
else
    echo "✗ API 网关无响应"
fi

echo ""
echo "=========================================="
echo "服务启动完成"
echo "=========================================="
echo ""
echo "服务地址:"
echo "  - API 网关: http://localhost:8000"
echo "  - system-config: http://localhost:8007"
echo ""
echo "查看日志:"
echo "  - system-config: tail -f /tmp/system-config.log"
echo "  - API 网关: tail -f /tmp/api-gateway.log"
echo ""
echo "测试验证码:"
echo "  curl http://localhost:8000/api/auth/captcha -o /tmp/captcha.png"







