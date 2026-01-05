#!/bin/bash
# 启动 PostgreSQL 服务

echo "启动 PostgreSQL..."

# 检测操作系统
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
else
    echo "不支持的操作系统: $OSTYPE"
    exit 1
fi

# 检查 PostgreSQL 是否已安装
if ! command -v psql &> /dev/null; then
    echo "错误: PostgreSQL 未安装"
    if [[ "$OS" == "macOS" ]]; then
        echo "请先安装: brew install postgresql@14"
    else
        echo "请先安装: sudo apt-get install postgresql-14"
    fi
    exit 1
fi

# 检查是否已运行
if pg_isready &> /dev/null; then
    echo "✓ PostgreSQL 已在运行"
    exit 0
fi

# 尝试启动
if [[ "$OS" == "macOS" ]]; then
    # 方法1: 使用 brew services
    if command -v brew &> /dev/null; then
        echo "尝试使用 brew services 启动..."
        brew services start postgresql@14 2>/dev/null && sleep 2
        
        if pg_isready &> /dev/null; then
            echo "✓ PostgreSQL 启动成功"
            exit 0
        fi
        
        # 方法2: 清理 LaunchAgent 后重试
        echo "brew services 启动失败，清理损坏的 LaunchAgent..."
        brew services stop postgresql@14 2>/dev/null || true
        launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist 2>/dev/null || true
        rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist
        echo "重新尝试启动..."
        brew services start postgresql@14 2>/dev/null && sleep 3
        
        if pg_isready &> /dev/null; then
            echo "✓ PostgreSQL 启动成功"
            exit 0
        fi
        
        # 方法3: 手动启动
        echo "尝试手动启动..."
        if [ -d "/opt/homebrew/var/postgresql@14" ]; then
            pg_ctl -D /opt/homebrew/var/postgresql@14 start 2>/dev/null && sleep 2
        elif [ -d "/usr/local/var/postgresql@14" ]; then
            pg_ctl -D /usr/local/var/postgresql@14 start 2>/dev/null && sleep 2
        fi
    else
        # 直接手动启动
        if [ -d "/opt/homebrew/var/postgresql@14" ]; then
            pg_ctl -D /opt/homebrew/var/postgresql@14 start 2>/dev/null && sleep 2
        elif [ -d "/usr/local/var/postgresql@14" ]; then
            pg_ctl -D /usr/local/var/postgresql@14 start 2>/dev/null && sleep 2
        fi
    fi
    
elif [[ "$OS" == "Linux" ]]; then
    echo "使用 systemctl 启动..."
    sudo systemctl start postgresql 2>/dev/null && sleep 2
fi

# 最终检查
if pg_isready &> /dev/null; then
    echo "✓ PostgreSQL 启动成功"
    exit 0
else
    echo "✗ PostgreSQL 启动失败"
    echo ""
    echo "请手动启动 PostgreSQL:"
    if [[ "$OS" == "macOS" ]]; then
        echo "  1. brew services start postgresql@14"
        echo "  2. 如果失败，查看: docs/TROUBLESHOOTING_POSTGRESQL.md"
        echo "  3. 或手动启动: pg_ctl -D /opt/homebrew/var/postgresql@14 start"
    else
        echo "  sudo systemctl start postgresql"
    fi
    exit 1
fi

