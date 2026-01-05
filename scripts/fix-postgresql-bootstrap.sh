#!/bin/bash
# 修复 PostgreSQL Bootstrap 失败问题

echo "=========================================="
echo "修复 PostgreSQL Bootstrap 失败问题"
echo "=========================================="
echo ""

# 检查 PostgreSQL 是否已安装
if ! command -v psql &> /dev/null; then
    echo "错误: PostgreSQL 未安装"
    echo "请先安装: brew install postgresql@14"
    exit 1
fi

# 检查是否已运行
if pg_isready &> /dev/null; then
    echo "✓ PostgreSQL 已在运行"
    exit 0
fi

echo "步骤 1: 停止现有服务..."
brew services stop postgresql@14 2>/dev/null || true

echo "步骤 2: 卸载 LaunchAgent..."
launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist 2>/dev/null || true

echo "步骤 3: 删除损坏的 plist 文件..."
if [ -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist ]; then
    rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist || {
        echo "警告: 无法删除 plist 文件（可能需要权限）"
        echo "请手动删除: rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist"
    }
else
    echo "plist 文件不存在，跳过"
fi

echo "步骤 4: 查找数据目录..."
# 尝试多个可能的位置
if [ -d "/opt/homebrew/var/postgresql@14" ]; then
    DATA_DIR="/opt/homebrew/var/postgresql@14"
elif [ -d "/usr/local/var/postgresql@14" ]; then
    DATA_DIR="/usr/local/var/postgresql@14"
elif [ -d "$HOME/.homebrew/var/postgresql@14" ]; then
    DATA_DIR="$HOME/.homebrew/var/postgresql@14"
else
    echo "警告: 未找到数据目录，尝试查找..."
    # 尝试使用 brew info 查找
    BREW_INFO=$(brew info postgresql@14 2>/dev/null | grep -i "data directory" || true)
    if [ -n "$BREW_INFO" ]; then
        echo "找到信息: $BREW_INFO"
    fi
    DATA_DIR=""
fi

if [ -n "$DATA_DIR" ]; then
    echo "数据目录: $DATA_DIR"
    echo "检查数据目录权限..."
    if [ ! -w "$DATA_DIR" ]; then
        echo "数据目录权限可能有问题，但无法自动修复（需要 sudo）"
        echo "如果需要，可以手动修复: sudo chown -R \$(whoami) $DATA_DIR"
    fi
fi

if [ -n "$DATA_DIR" ]; then
    echo "数据目录: $DATA_DIR"
    # 检查权限
    if [ ! -w "$DATA_DIR" ]; then
        echo "修复数据目录权限..."
        sudo chown -R $(whoami) "$DATA_DIR" 2>/dev/null || true
    fi
fi

echo "步骤 5: 重新启动服务..."
brew services start postgresql@14

echo "等待服务启动..."
sleep 3

# 检查是否成功
if pg_isready &> /dev/null; then
    echo ""
    echo "✓ PostgreSQL 启动成功！"
    echo ""
    echo "验证:"
    pg_isready
    exit 0
else
    echo ""
    echo "✗ 自动启动仍然失败，尝试手动启动..."
    
    if [ -n "$DATA_DIR" ]; then
        echo "手动启动命令:"
        echo "  pg_ctl -D $DATA_DIR start"
        echo ""
        echo "执行手动启动..."
        pg_ctl -D "$DATA_DIR" start 2>/dev/null && sleep 2
        
        if pg_isready &> /dev/null; then
            echo "✓ PostgreSQL 手动启动成功！"
            exit 0
        fi
    fi
    
    echo ""
    echo "✗ PostgreSQL 启动失败"
    echo ""
    echo "请尝试以下方法:"
    echo "1. 查看日志: tail -f $DATA_DIR/log/postgresql.log"
    echo "2. 检查数据目录: ls -la $DATA_DIR"
    echo "3. 重新初始化数据库: initdb $DATA_DIR"
    echo "4. 查看详细文档: docs/TROUBLESHOOTING_POSTGRESQL.md"
    exit 1
fi

