#!/bin/bash
# 启动 system-config 服务

PROJECT_ROOT="/Users/yue/CursorTest/DataRisk"
SERVICE_DIR="$PROJECT_ROOT/backend/system-config"
PORT=8007

echo "启动 system-config 服务（端口 $PORT）..."

# 检查服务是否已在运行
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "✓ system-config 服务已在运行（端口 $PORT）"
    exit 0
fi

# 检查目录是否存在
if [ ! -d "$SERVICE_DIR" ]; then
    echo "✗ 服务目录不存在: $SERVICE_DIR"
    exit 1
fi

# 检查 main.py 是否存在
if [ ! -f "$SERVICE_DIR/main.py" ]; then
    echo "✗ main.py 不存在: $SERVICE_DIR/main.py"
    exit 1
fi

# 检查 Python 依赖
echo "检查 Python 依赖..."
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "⚠ FastAPI 未安装，尝试安装依赖..."
    cd "$SERVICE_DIR"
    if [ -f "requirements.txt" ]; then
        pip3 install -r requirements.txt || {
            echo "✗ 依赖安装失败"
            echo "请手动安装: cd $SERVICE_DIR && pip3 install -r requirements.txt"
            exit 1
        }
    else
        echo "⚠ requirements.txt 不存在，尝试安装共享依赖..."
        cd "$PROJECT_ROOT/shared"
        pip3 install -r requirements.txt || {
            echo "✗ 依赖安装失败"
            exit 1
        }
    fi
fi

# 启动服务
cd "$SERVICE_DIR"
echo "正在启动服务..."
echo "工作目录: $(pwd)"

# 检测 uvicorn 命令
if command -v uvicorn &> /dev/null; then
    UVICORN_CMD="uvicorn"
elif python3 -m uvicorn --version &> /dev/null 2>&1; then
    UVICORN_CMD="python3 -m uvicorn"
else
    echo "✗ uvicorn 未找到"
    echo ""
    echo "安装 uvicorn:"
    echo "  pip3 install uvicorn[standard]"
    echo "  或"
    echo "  cd $SERVICE_DIR && pip3 install -r requirements.txt"
    exit 1
fi

echo "使用命令: $UVICORN_CMD main:app --reload --port $PORT"

# 检查端口是否被占用
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    PID=$(lsof -Pi :$PORT -sTCP:LISTEN -t)
    echo "⚠ 端口 $PORT 已被占用（PID: $PID）"
    echo "停止现有进程..."
    kill -9 $PID 2>/dev/null || true
    sleep 1
fi

# 尝试启动服务
echo "启动服务..."
$UVICORN_CMD main:app --reload --port $PORT > /tmp/system-config.log 2>&1 &
PID=$!

# 等待服务启动
echo "等待服务启动..."
for i in {1..5}; do
    sleep 1
    if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        echo "✓ system-config 服务启动成功（PID: $PID，端口: $PORT）"
        echo "日志文件: /tmp/system-config.log"
        echo ""
        echo "测试服务:"
        curl -s http://localhost:$PORT/health && echo "" || echo "服务启动但健康检查失败"
        echo ""
        echo "查看日志: tail -f /tmp/system-config.log"
        exit 0
    fi
done

# 如果启动失败
echo "✗ system-config 服务启动失败"
echo ""
echo "可能的原因:"
echo "  1. 端口被占用"
echo "  2. 依赖未安装"
echo "  3. 代码错误"
echo ""
echo "查看日志:"
tail -20 /tmp/system-config.log
echo ""
echo "手动启动（查看详细错误）:"
echo "  cd $SERVICE_DIR"
echo "  uvicorn main:app --reload --port $PORT"
echo "  或（如果 uvicorn 不在 PATH 中）:"
echo "  python3 -m uvicorn main:app --reload --port $PORT"
exit 1

