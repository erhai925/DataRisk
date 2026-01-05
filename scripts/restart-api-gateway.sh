#!/bin/bash

# 重启 API Gateway 服务脚本

SERVICE_NAME="API Gateway"
PORT=8000
SERVICE_DIR="backend/api-gateway"
LOG_FILE="/tmp/api-gateway.log"

echo "=========================================="
echo "重启 $SERVICE_NAME 服务 (端口 $PORT)"
echo "=========================================="

# 1. 查找并停止占用端口的进程
echo "1. 检查端口 $PORT 占用情况..."
PIDS=$(lsof -ti:$PORT 2>/dev/null)

if [ -n "$PIDS" ]; then
    echo "   找到占用端口的进程: $PIDS"
    echo "   正在停止这些进程..."
    for PID in $PIDS; do
        kill -9 $PID 2>/dev/null && echo "   ✓ 已停止进程 $PID" || echo "   ✗ 无法停止进程 $PID"
    done
    sleep 2
else
    echo "   ✓ 端口 $PORT 未被占用"
fi

# 2. 再次确认端口已释放
REMAINING=$(lsof -ti:$PORT 2>/dev/null)
if [ -n "$REMAINING" ]; then
    echo "   ⚠ 警告: 端口仍被占用: $REMAINING"
    echo "   请手动检查: lsof -i:$PORT"
else
    echo "   ✓ 端口已释放"
fi

# 3. 切换到服务目录
cd "$(dirname "$0")/.." || exit 1
SERVICE_PATH="$PWD/$SERVICE_DIR"

if [ ! -d "$SERVICE_PATH" ]; then
    echo "✗ 错误: 服务目录不存在: $SERVICE_PATH"
    exit 1
fi

echo ""
echo "2. 启动 $SERVICE_NAME 服务..."
echo "   服务目录: $SERVICE_PATH"
echo "   日志文件: $LOG_FILE"

# 4. 启动服务
cd "$SERVICE_PATH" || exit 1

# 使用 nohup 在后台运行，并将输出重定向到日志文件
nohup python3 -m uvicorn main:app --reload --port $PORT > "$LOG_FILE" 2>&1 &
NEW_PID=$!

echo "   服务已启动，PID: $NEW_PID"
echo ""

# 5. 等待服务启动
echo "3. 等待服务启动..."
sleep 3

# 6. 检查服务健康状态
echo "4. 检查服务健康状态..."
HEALTH_CHECK=$(curl -s http://localhost:$PORT/health 2>&1)

if echo "$HEALTH_CHECK" | grep -q "healthy\|status"; then
    echo "   ✓ 服务运行正常"
    echo "   健康检查响应: $HEALTH_CHECK"
else
    echo "   ⚠ 警告: 服务可能未正常启动"
    echo "   健康检查响应: $HEALTH_CHECK"
    echo "   请查看日志: tail -f $LOG_FILE"
fi

echo ""
echo "=========================================="
echo "完成！"
echo "=========================================="
echo "查看日志: tail -f $LOG_FILE"
echo "停止服务: kill $NEW_PID"
echo "检查端口: lsof -i:$PORT"




