#!/bin/bash
# 启动所有后端服务

PROJECT_ROOT="/Users/yue/CursorTest/DataRisk"

echo "=========================================="
echo "启动所有后端服务"
echo "=========================================="
echo ""

# 检查 uvicorn
if ! command -v uvicorn &> /dev/null && ! python3 -m uvicorn --version &> /dev/null 2>&1; then
    echo "✗ uvicorn 未找到，请先安装: pip3 install uvicorn[standard]"
    exit 1
fi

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

# 启动服务的函数
start_service() {
    local service_dir=$1
    local port=$2
    local service_name=$3
    local log_file="/tmp/${service_dir}.log"
    
    # 检查端口是否已被占用
    local existing_pid=$(lsof -ti:$port 2>/dev/null | head -1)
    if [ -n "$existing_pid" ]; then
        # 检查是否是有效的服务进程
        if ps -p $existing_pid >/dev/null 2>&1; then
            # 尝试健康检查确认服务正常
            if curl -s http://localhost:$port/health >/dev/null 2>&1 || curl -s http://localhost:$port >/dev/null 2>&1; then
                echo "✓ $service_name (端口 $port) - 已在运行 (PID: $existing_pid)"
                return 0
            else
                echo "⚠ 端口 $port 被占用但服务可能异常，正在清理..."
                kill -9 $existing_pid 2>/dev/null || true
                sleep 1
            fi
        else
            # 进程不存在但端口被占用，清理端口
            echo "⚠ 端口 $port 被占用但进程不存在，正在清理..."
            kill -9 $existing_pid 2>/dev/null || true
            sleep 1
        fi
    fi
    
    echo "启动 $service_name (端口 $port)..."
    cd "$PROJECT_ROOT/backend/$service_dir"
    
    # 启动服务
    if command -v uvicorn &> /dev/null; then
        uvicorn main:app --reload --port $port > "$log_file" 2>&1 &
    else
        python3 -m uvicorn main:app --reload --port $port > "$log_file" 2>&1 &
    fi
    
    local pid=$!
    sleep 3  # 增加等待时间，确保服务完全启动
    
    # 检查服务是否启动成功 - 使用多种方法验证
    local is_running=false
    
    # 方法1: 检查端口是否被监听
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        is_running=true
    fi
    
    # 方法2: 检查进程是否还在运行
    if kill -0 $pid 2>/dev/null; then
        is_running=true
    fi
    
    # 方法3: 尝试健康检查（如果服务有健康检查端点）
    if curl -s http://localhost:$port/health >/dev/null 2>&1; then
        is_running=true
    fi
    
    if [ "$is_running" = true ]; then
        echo "✓ $service_name 启动成功 (PID: $pid, 端口: $port)"
        return 0
    else
        # 检查日志中是否有错误
        if grep -q "ERROR\|Error\|error" "$log_file" 2>/dev/null; then
            echo "✗ $service_name 启动失败，查看日志: tail -f $log_file"
            tail -5 "$log_file" 2>/dev/null | grep -i error || true
        else
            echo "⚠ $service_name 可能未完全启动，请检查: tail -f $log_file"
        fi
        return 1
    fi
}

# 启动所有服务
failed_services=()
for service in "${services[@]}"; do
    service_dir="${service%%:*}"
    port="${service##*:}"
    # 将 service_dir 转换为显示名称（如 "api-gateway" -> "API Gateway"）
    service_name=$(echo "$service_dir" | tr '-' ' ' | awk '{for(i=1;i<=NF;i++) $i=toupper(substr($i,1,1)) substr($i,2)}1')
    
    if ! start_service "$service_dir" "$port" "$service_name"; then
        failed_services+=("$service_name")
    fi
done

echo ""
echo "=========================================="
if [ ${#failed_services[@]} -eq 0 ]; then
    echo "✓ 所有服务启动成功"
    echo ""
    echo "服务地址:"
    for service in "${services[@]}"; do
        port="${service##*:}"
        service_name="${service%%:*}"
        echo "  - $service_name: http://localhost:$port"
    done
    echo ""
    echo "查看日志:"
    for service in "${services[@]}"; do
        service_dir="${service%%:*}"
        echo "  - $service_dir: tail -f /tmp/$service_dir.log"
    done
    exit 0
else
    echo "✗ 部分服务启动失败:"
    for service in "${failed_services[@]}"; do
        echo "  - $service"
    done
    echo ""
    echo "请检查日志文件或手动启动失败的服务"
    exit 1
fi

