#!/bin/bash
# 检查 system-config 服务状态

PROJECT_ROOT="/Users/yue/CursorTest/DataRisk"
SERVICE_DIR="$PROJECT_ROOT/backend/system-config"
PORT=8007

echo "检查 system-config 服务状态..."
echo ""

# 检查端口是否被占用
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    PID=$(lsof -Pi :$PORT -sTCP:LISTEN -t)
    echo "✓ 端口 $PORT 已被占用（PID: $PID）"
    echo ""
    echo "测试服务:"
    curl -s http://localhost:$PORT/health || echo "服务无响应"
else
    echo "✗ 端口 $PORT 未被占用，服务未运行"
    echo ""
    echo "启动服务:"
    echo "  1. make start-system-config"
    echo "  2. 或 cd backend/system-config && uvicorn main:app --reload --port 8007"
fi

echo ""
echo "检查服务目录:"
if [ -d "$SERVICE_DIR" ]; then
    echo "✓ 服务目录存在: $SERVICE_DIR"
    if [ -f "$SERVICE_DIR/main.py" ]; then
        echo "✓ main.py 存在"
    else
        echo "✗ main.py 不存在"
    fi
else
    echo "✗ 服务目录不存在: $SERVICE_DIR"
fi

echo ""
echo "检查依赖:"
if [ -f "$SERVICE_DIR/requirements.txt" ]; then
    echo "✓ requirements.txt 存在"
    echo "  安装依赖: cd $SERVICE_DIR && pip3 install -r requirements.txt"
else
    echo "⚠ requirements.txt 不存在"
fi







