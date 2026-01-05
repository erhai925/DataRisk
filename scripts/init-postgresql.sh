#!/bin/bash
# 初始化并启动 PostgreSQL

echo "=========================================="
echo "初始化 PostgreSQL"
echo "=========================================="
echo ""

# 检查 PostgreSQL 是否已安装
if ! command -v psql &> /dev/null; then
    echo "错误: PostgreSQL 未安装"
    echo "请先安装: brew install postgresql@14"
    exit 1
fi

# 检测操作系统
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
else
    echo "不支持的操作系统: $OSTYPE"
    exit 1
fi

# 查找数据目录
if [[ "$OS" == "macOS" ]]; then
    if [ -d "/opt/homebrew/var/postgresql@14" ]; then
        DATA_DIR="/opt/homebrew/var/postgresql@14"
    elif [ -d "/usr/local/var/postgresql@14" ]; then
        DATA_DIR="/usr/local/var/postgresql@14"
    else
        # 尝试查找
        POSSIBLE_DIRS=(
            "/opt/homebrew/var/postgresql@14"
            "/usr/local/var/postgresql@14"
            "$HOME/.homebrew/var/postgresql@14"
        )
        
        DATA_DIR=""
        for dir in "${POSSIBLE_DIRS[@]}"; do
            if [ -d "$dir" ]; then
                DATA_DIR="$dir"
                break
            fi
        done
        
        if [ -z "$DATA_DIR" ]; then
            echo "未找到数据目录，需要初始化..."
            # 尝试确定 Homebrew 前缀
            if [ -d "/opt/homebrew" ]; then
                DATA_DIR="/opt/homebrew/var/postgresql@14"
            else
                DATA_DIR="/usr/local/var/postgresql@14"
            fi
        fi
    fi
else
    DATA_DIR="/var/lib/postgresql/14/main"
fi

echo "数据目录: $DATA_DIR"

# 检查数据目录是否存在
if [ ! -d "$DATA_DIR" ]; then
    echo ""
    echo "数据目录不存在，需要初始化..."
    echo "创建数据目录: $DATA_DIR"
    mkdir -p "$DATA_DIR"
    
    echo "初始化数据库..."
    initdb -D "$DATA_DIR" 2>/dev/null || {
        echo "初始化失败，尝试使用 postgres 用户..."
        if [[ "$OS" == "Linux" ]]; then
            sudo -u postgres initdb -D "$DATA_DIR" 2>/dev/null || {
                echo "错误: 无法初始化数据库"
                exit 1
            }
        else
            echo "错误: 无法初始化数据库"
            exit 1
        fi
    }
    echo "✓ 数据库初始化完成"
fi

# 检查是否已运行
if pg_isready &> /dev/null; then
    echo "✓ PostgreSQL 已在运行"
    exit 0
fi

# 尝试启动
echo ""
echo "启动 PostgreSQL..."

if [[ "$OS" == "macOS" ]]; then
    # 方法1: 使用 brew services
    if command -v brew &> /dev/null; then
        # 先清理可能损坏的 LaunchAgent
        brew services stop postgresql@14 2>/dev/null || true
        launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist 2>/dev/null || true
        rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist
        
        echo "尝试使用 brew services 启动..."
        brew services start postgresql@14 2>/dev/null && sleep 3
        
        if pg_isready &> /dev/null; then
            echo "✓ PostgreSQL 启动成功"
            exit 0
        fi
    fi
    
    # 方法2: 手动启动
    echo "使用手动方式启动..."
    pg_ctl -D "$DATA_DIR" start 2>/dev/null && sleep 2
    
elif [[ "$OS" == "Linux" ]]; then
    sudo systemctl start postgresql 2>/dev/null && sleep 2
fi

# 检查是否成功
if pg_isready &> /dev/null; then
    echo "✓ PostgreSQL 启动成功！"
    echo ""
    echo "验证:"
    pg_isready
    exit 0
else
    echo "✗ PostgreSQL 启动失败"
    echo ""
    echo "请手动启动:"
    echo "  pg_ctl -D $DATA_DIR start"
    echo ""
    echo "或查看日志:"
    if [ -f "$DATA_DIR/log/postgresql.log" ]; then
        echo "  tail -f $DATA_DIR/log/postgresql.log"
    fi
    exit 1
fi







