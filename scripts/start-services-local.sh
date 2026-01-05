#!/bin/bash
# 启动本地服务

PROJECT_ROOT="/Users/yue/CursorTest/DataRisk"

echo "检查本地服务状态..."

# 检查服务是否运行
check_service() {
    local service=$1
    local check_cmd=$2
    
    if eval "$check_cmd" &> /dev/null; then
        echo "✓ $service 运行中"
        return 0
    else
        echo "✗ $service 未运行"
        return 1
    fi
}

# 启动 PostgreSQL
if ! check_service "PostgreSQL" "pg_isready"; then
    echo "尝试启动 PostgreSQL..."
    
    # 检测操作系统
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS: 尝试使用 brew services
        if command -v brew &> /dev/null; then
            brew services start postgresql@14 2>/dev/null && sleep 2 || {
                echo "brew services 启动失败，尝试手动启动..."
                # 尝试手动启动
                if [ -d "/opt/homebrew/var/postgresql@14" ]; then
                    pg_ctl -D /opt/homebrew/var/postgresql@14 start 2>/dev/null && sleep 2 || true
                elif [ -d "/usr/local/var/postgresql@14" ]; then
                    pg_ctl -D /usr/local/var/postgresql@14 start 2>/dev/null && sleep 2 || true
                fi
            }
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux: 使用 systemctl
        sudo systemctl start postgresql 2>/dev/null && sleep 2 || true
    fi
    
    # 再次检查
    if ! check_service "PostgreSQL" "pg_isready"; then
        echo ""
        echo "错误: PostgreSQL 无法启动"
        echo ""
        echo "请手动启动 PostgreSQL:"
        if [[ "$OSTYPE" == "darwin"* ]]; then
            echo "  1. brew services start postgresql@14"
            echo "  2. 如果失败，查看: docs/TROUBLESHOOTING_POSTGRESQL.md"
            echo "  3. 或手动启动: pg_ctl -D /opt/homebrew/var/postgresql@14 start"
        else
            echo "  sudo systemctl start postgresql"
        fi
        exit 1
    fi
fi

# 检查 Redis
if ! check_service "Redis" "redis-cli ping"; then
    echo "尝试启动 Redis..."
    
    if [[ "$OSTYPE" == "darwin"* ]]; then
        if command -v brew &> /dev/null; then
            brew services start redis 2>/dev/null && sleep 1 || {
                redis-server --daemonize yes 2>/dev/null || true
            }
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo systemctl start redis 2>/dev/null && sleep 1 || true
    fi
    
    # 再次检查
    if ! check_service "Redis" "redis-cli ping"; then
        echo ""
        echo "错误: Redis 无法启动"
        echo ""
        echo "请手动启动 Redis:"
        if [[ "$OSTYPE" == "darwin"* ]]; then
            echo "  brew services start redis"
        else
            echo "  sudo systemctl start redis"
        fi
        exit 1
    fi
fi

# 检查 RabbitMQ (可选)
if command -v rabbitmqctl &> /dev/null; then
    if ! check_service "RabbitMQ" "rabbitmqctl status"; then
        echo "⚠ RabbitMQ 未运行 (可选服务)"
    fi
else
    echo "⚠ RabbitMQ 未安装 (可选服务，可以跳过)"
fi

echo ""
echo "✓ 所有必需服务运行正常，可以启动应用服务"
echo ""

