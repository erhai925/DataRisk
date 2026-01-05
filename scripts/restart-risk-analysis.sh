#!/bin/bash
# 重启风险分析服务

echo "========================================="
echo "重启风险分析服务 (端口 8004)"
echo "========================================="

# 查找并停止占用8004端口的进程
echo "1. 停止现有服务..."
PIDS=$(lsof -ti:8004 2>/dev/null | tr '\n' ' ')
if [ -n "$PIDS" ]; then
    echo "   找到进程: $PIDS"
    # 逐个处理每个PID（处理多行输出）
    for PID in $PIDS; do
        PID=$(echo "$PID" | tr -d ' ')  # 去除空格
        if [ -n "$PID" ] && [ "$PID" != "" ] && kill -0 "$PID" 2>/dev/null; then
            echo "   停止进程 $PID..."
            # 尝试优雅停止
            kill "$PID" 2>/dev/null
            sleep 1
            # 如果还在运行，强制停止
            if kill -0 "$PID" 2>/dev/null; then
                echo "   强制停止进程 $PID..."
                kill -9 "$PID" 2>/dev/null
                sleep 1
            fi
        fi
    done
    echo "   ✓ 已停止所有进程"
else
    echo "   ✓ 没有运行中的服务"
fi

# 等待端口释放
echo "   等待端口释放..."
sleep 3

# 再次检查端口是否已释放
REMAINING_PIDS=$(lsof -ti:8004 2>/dev/null | tr '\n' ' ')
if [ -n "$REMAINING_PIDS" ]; then
    echo "   ⚠ 警告: 端口仍被占用 (PID: $REMAINING_PIDS)"
    echo "   尝试强制清理..."
    # 逐个强制停止
    for PID in $REMAINING_PIDS; do
        PID=$(echo "$PID" | tr -d ' ')  # 去除空格
        if [ -n "$PID" ] && [ "$PID" != "" ]; then
            kill -9 "$PID" 2>/dev/null
        fi
    done
    sleep 3
    # 最后检查
    FINAL_CHECK=$(lsof -ti:8004 2>/dev/null | tr '\n' ' ')
    if [ -n "$FINAL_CHECK" ]; then
        echo "   ✗ 错误: 无法释放端口"
        echo "   请手动检查并停止进程:"
        echo "   lsof -i:8004"
        echo "   kill -9 <PID>"
        exit 1
    fi
fi
echo "   ✓ 端口已释放"

# 启动服务
echo "2. 启动风险分析服务..."
cd "$(dirname "$0")/../backend/risk-analysis" || exit 1

# 检查uvicorn是否可用
if command -v uvicorn &> /dev/null; then
    UVICORN_CMD="uvicorn"
elif python3 -m uvicorn --help &> /dev/null; then
    UVICORN_CMD="python3 -m uvicorn"
else
    echo "   ✗ 错误: 找不到 uvicorn 命令"
    echo "   请安装: pip install uvicorn"
    exit 1
fi

# 启动服务（后台运行）
nohup $UVICORN_CMD main:app --reload --port 8004 > /tmp/risk-analysis.log 2>&1 &
SERVICE_PID=$!

sleep 3

# 检查服务是否启动成功
if ps -p $SERVICE_PID > /dev/null 2>&1; then
    echo "   ✓ 服务已启动 (PID: $SERVICE_PID)"
    echo "   ✓ 日志文件: /tmp/risk-analysis.log"
    echo ""
    echo "3. 检查服务健康状态..."
    sleep 2
    if curl -s http://localhost:8004/health > /dev/null 2>&1; then
        echo "   ✓ 服务运行正常"
    else
        echo "   ⚠ 警告: 服务可能未完全启动，请查看日志: tail -f /tmp/risk-analysis.log"
    fi
else
    echo "   ✗ 服务启动失败，请查看日志: tail -f /tmp/risk-analysis.log"
    exit 1
fi

echo ""
echo "========================================="
echo "完成！"
echo "========================================="
echo "查看日志: tail -f /tmp/risk-analysis.log"
echo "停止服务: kill $SERVICE_PID 或 lsof -ti:8004 | xargs kill -9"

