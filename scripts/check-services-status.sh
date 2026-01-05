#!/bin/bash
# 检查所有服务的状态

PROJECT_ROOT="/Users/yue/CursorTest/DataRisk"

echo "=========================================="
echo "检查服务状态"
echo "=========================================="
echo ""

# 定义服务列表
services=(
    "api-gateway:8000"
    "assessment-prep:8001"
    "risk-assessment:8002"
    "tech-detection:8003"
    "risk-analysis:8004"
    "risk-disposal:8005"
    "report:8006"
    "system-config:8007"
)

all_healthy=true

for service in "${services[@]}"; do
    service_dir="${service%%:*}"
    port="${service##*:}"
    service_name=$(echo "$service_dir" | tr '-' ' ' | awk '{for(i=1;i<=NF;i++) $i=toupper(substr($i,1,1)) substr($i,2)}1')
    
    # 检查端口
    pid=$(lsof -ti:$port 2>/dev/null | head -1)
    
    if [ -n "$pid" ]; then
        # 检查进程是否还在运行
        if ps -p $pid >/dev/null 2>&1; then
            # 尝试健康检查
            health_response=$(curl -s http://localhost:$port/health 2>&1)
            if echo "$health_response" | grep -q "healthy\|status" || [ $? -eq 0 ]; then
                echo "✓ $service_name (端口 $port) - 运行中 (PID: $pid)"
            else
                # 尝试访问根路径
                root_response=$(curl -s http://localhost:$port/ 2>&1)
                if [ $? -eq 0 ] && [ -n "$root_response" ]; then
                    echo "✓ $service_name (端口 $port) - 运行中 (PID: $pid, 无健康检查端点)"
                else
                    echo "⚠ $service_name (端口 $port) - 进程存在但无响应 (PID: $pid)"
                    all_healthy=false
                fi
            fi
        else
            echo "✗ $service_name (端口 $port) - 进程不存在"
            all_healthy=false
        fi
    else
        echo "✗ $service_name (端口 $port) - 未运行"
        all_healthy=false
    fi
done

echo ""
echo "=========================================="
if [ "$all_healthy" = true ]; then
    echo "✓ 所有服务运行正常"
    exit 0
else
    echo "✗ 部分服务未运行或异常"
    echo ""
    echo "启动服务: make start-all-backend"
    exit 1
fi





