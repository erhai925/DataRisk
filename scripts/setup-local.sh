#!/bin/bash
# 本地环境设置脚本

set -e

PROJECT_ROOT="/Users/yue/CursorTest/DataRisk"

echo "=========================================="
echo "数据安全风险评估管理平台 - 本地环境设置"
echo "=========================================="
echo ""

# 检查操作系统
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
else
    echo "不支持的操作系统: $OSTYPE"
    exit 1
fi

echo "检测到操作系统: $OS"
echo ""

# 检查 Python
echo "检查 Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Python 已安装: $PYTHON_VERSION"
    
    # 检查 pip
    if command -v pip3 &> /dev/null || python3 -m pip --version &> /dev/null; then
        echo "✓ pip 可用"
        PIP_CMD="pip3"
        if ! command -v pip3 &> /dev/null; then
            PIP_CMD="python3 -m pip"
        fi
    else
        echo "✗ pip 未安装"
        echo "安装 pip:"
        if [[ "$OS" == "macOS" ]]; then
            echo "  python3 -m ensurepip --upgrade"
            echo "  或: curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py && python3 get-pip.py"
        elif [[ "$OS" == "Linux" ]]; then
            echo "  Ubuntu/Debian: sudo apt-get install python3-pip"
            echo "  CentOS/RHEL: sudo yum install python3-pip"
        fi
        exit 1
    fi
else
    echo "✗ Python 未安装"
    if [[ "$OS" == "macOS" ]]; then
        echo "安装方式:"
        if command -v brew &> /dev/null; then
            echo "  使用 Homebrew:"
            echo "    brew install python@3.11"
        else
            echo "  1. 安装 Homebrew (推荐)"
            echo "  2. 然后运行: brew install python@3.11"
            echo ""
            echo "  或下载官方安装包:"
            echo "    https://www.python.org/downloads/"
        fi
    elif [[ "$OS" == "Linux" ]]; then
        echo "请使用包管理器安装:"
        echo "  Ubuntu/Debian: sudo apt-get install python3 python3-pip"
        echo "  CentOS/RHEL: sudo yum install python3 python3-pip"
    fi
    exit 1
fi

echo ""

# 检查并安装 PostgreSQL
echo "检查 PostgreSQL..."
if command -v psql &> /dev/null; then
    echo "✓ PostgreSQL 已安装: $(psql --version)"
else
    echo "✗ PostgreSQL 未安装"
    if [[ "$OS" == "macOS" ]]; then
        echo "安装方式:"
        if command -v brew &> /dev/null; then
            echo "  使用 Homebrew:"
            echo "    brew install postgresql@14"
            echo "    brew services start postgresql@14"
        else
            echo "  1. 安装 Homebrew (推荐):"
            echo "     如果遇到网络问题，请使用国内镜像:"
            echo "     export HOMEBREW_BREW_GIT_REMOTE=\"https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git\""
            echo "     export HOMEBREW_CORE_GIT_REMOTE=\"https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git\""
            echo "     /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo "     详细说明: docs/INSTALL_HOMEBREW_CN.md"
            echo "  2. 然后运行: brew install postgresql@14 && brew services start postgresql@14"
            echo ""
            echo "  或使用官方安装包:"
            echo "    https://www.postgresql.org/download/macosx/"
        fi
    elif [[ "$OS" == "Linux" ]]; then
        echo "请使用包管理器安装:"
        echo "  Ubuntu/Debian: sudo apt-get install postgresql-14"
        echo "  CentOS/RHEL: sudo yum install postgresql14-server"
    fi
    exit 1
fi

# 检查并安装 Redis
echo "检查 Redis..."
if command -v redis-cli &> /dev/null; then
    echo "✓ Redis 已安装: $(redis-cli --version)"
else
    echo "✗ Redis 未安装"
    if [[ "$OS" == "macOS" ]]; then
        echo "安装方式:"
        if command -v brew &> /dev/null; then
            echo "  使用 Homebrew:"
            echo "    brew install redis"
            echo "    brew services start redis"
        else
            echo "  1. 安装 Homebrew (推荐):"
            echo "     如果遇到网络问题，请使用国内镜像:"
            echo "     export HOMEBREW_BREW_GIT_REMOTE=\"https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git\""
            echo "     export HOMEBREW_CORE_GIT_REMOTE=\"https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git\""
            echo "     /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo "     详细说明: docs/INSTALL_HOMEBREW_CN.md"
            echo "  2. 然后运行: brew install redis && brew services start redis"
            echo ""
            echo "  或从源码编译:"
            echo "    https://redis.io/download"
        fi
    elif [[ "$OS" == "Linux" ]]; then
        echo "请使用包管理器安装:"
        echo "  Ubuntu/Debian: sudo apt-get install redis-server"
        echo "  CentOS/RHEL: sudo yum install redis"
    fi
    exit 1
fi

# 检查并安装 RabbitMQ（可选）
echo "检查 RabbitMQ..."
if command -v rabbitmqctl &> /dev/null; then
    echo "✓ RabbitMQ 已安装: $(rabbitmqctl version)"
else
    echo "⚠ RabbitMQ 未安装（可选服务）"
    if [[ "$OS" == "macOS" ]]; then
        echo "安装方式:"
        if command -v brew &> /dev/null; then
            echo "  使用 Homebrew:"
            echo "    brew install rabbitmq"
            echo "    如果遇到 wxwidgets 等依赖下载失败，可以:"
            echo "    1. 使用源码编译: brew install --build-from-source rabbitmq"
            echo "    2. 或暂时跳过，项目仍可运行"
            echo "    brew services start rabbitmq"
        else
            echo "  1. 安装 Homebrew (推荐):"
            echo "     如果遇到网络问题，请使用国内镜像:"
            echo "     export HOMEBREW_BREW_GIT_REMOTE=\"https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git\""
            echo "     export HOMEBREW_CORE_GIT_REMOTE=\"https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git\""
            echo "     /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo "     详细说明: docs/INSTALL_HOMEBREW_CN.md"
            echo "  2. 然后运行: brew install rabbitmq && brew services start rabbitmq"
            echo ""
            echo "  或使用官方安装包:"
            echo "    https://www.rabbitmq.com/download.html"
        fi
    elif [[ "$OS" == "Linux" ]]; then
        echo "请参考官方文档安装:"
        echo "  https://www.rabbitmq.com/download.html"
    fi
    echo ""
    echo "注意: RabbitMQ 是可选的，如果安装困难可以暂时跳过"
    echo "项目可以在没有 RabbitMQ 的情况下运行，详见: docs/INSTALL_WITHOUT_RABBITMQ.md"
    echo "继续执行其他检查..."
fi

echo ""
echo "=========================================="
echo "初始化数据库..."
echo "=========================================="

# 创建数据库和用户
echo "创建数据库和用户..."

# 检测 PostgreSQL 超级用户（macOS Homebrew 使用当前系统用户）
CURRENT_USER=$(whoami)
PSQL_USER=""
if psql -U postgres -c "SELECT 1;" &> /dev/null 2>&1; then
    PSQL_USER="postgres"
elif psql -U "$CURRENT_USER" -c "SELECT 1;" &> /dev/null 2>&1; then
    PSQL_USER="$CURRENT_USER"
else
    PSQL_USER="$CURRENT_USER"  # 默认使用当前用户
fi

echo "使用 PostgreSQL 用户: $PSQL_USER"

psql -U "$PSQL_USER" -c "CREATE USER datarisk WITH PASSWORD 'datarisk123';" 2>/dev/null || echo "用户可能已存在"
psql -U "$PSQL_USER" -c "CREATE DATABASE datarisk OWNER datarisk;" 2>/dev/null || echo "数据库可能已存在"
psql -U "$PSQL_USER" -c "GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;" 2>/dev/null || true

echo "✓ 数据库初始化完成"
echo ""

# 检查服务状态
echo "=========================================="
echo "检查服务状态..."
echo "=========================================="

# 检查 PostgreSQL
if pg_isready -U datarisk -d datarisk &> /dev/null 2>&1; then
    echo "✓ PostgreSQL 运行中"
elif pg_isready &> /dev/null 2>&1; then
    echo "✓ PostgreSQL 运行中（但数据库可能未创建）"
else
    echo "✗ PostgreSQL 未运行"
    if [[ "$OS" == "macOS" ]]; then
        echo "启动命令: brew services start postgresql@14"
        echo ""
        echo "如果遇到 'Bootstrap failed' 错误，尝试:"
        echo "  1. brew services stop postgresql@14"
        echo "  2. rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist"
        echo "  3. brew services start postgresql@14"
        echo ""
        echo "或手动启动:"
        echo "  pg_ctl -D /opt/homebrew/var/postgresql@14 start"
        echo "  详细说明: docs/TROUBLESHOOTING_POSTGRESQL.md"
    elif [[ "$OS" == "Linux" ]]; then
        echo "启动命令: sudo systemctl start postgresql"
    fi
fi

# 检查 Redis
if redis-cli ping &> /dev/null; then
    echo "✓ Redis 运行中"
else
    echo "✗ Redis 未运行"
    if [[ "$OS" == "macOS" ]]; then
        echo "启动命令: brew services start redis"
    elif [[ "$OS" == "Linux" ]]; then
        echo "启动命令: sudo systemctl start redis"
    fi
fi

# 检查 RabbitMQ
if rabbitmqctl status &> /dev/null; then
    echo "✓ RabbitMQ 运行中"
else
    echo "✗ RabbitMQ 未运行"
    if [[ "$OS" == "macOS" ]]; then
        echo "启动命令: brew services start rabbitmq"
    elif [[ "$OS" == "Linux" ]]; then
        echo "启动命令: sudo systemctl start rabbitmq-server"
    fi
fi

echo ""
echo "=========================================="
echo "环境设置完成！"
echo "=========================================="
echo ""
echo "下一步:"
echo "1. 安装 Python 依赖: cd $PROJECT_ROOT/shared && $PIP_CMD install -r requirements.txt"
echo "2. 安装前端依赖: cd $PROJECT_ROOT/frontend && npm install"
echo "3. 启动服务: cd $PROJECT_ROOT && make dev-local"
echo ""

