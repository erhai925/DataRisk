#!/bin/bash
# 快速创建数据库用户和数据库

echo "=========================================="
echo "创建数据库用户和数据库"
echo "=========================================="
echo ""

# 检查PostgreSQL是否运行
echo "检查 PostgreSQL 状态..."
if ! pg_isready &> /dev/null; then
    echo "✗ PostgreSQL 未运行"
    echo ""
    echo "请先启动 PostgreSQL:"
    echo "  make start-postgresql"
    echo "  或"
    echo "  make init-postgresql"
    echo "  或"
    echo "  brew services start postgresql@14"
    echo ""
    exit 1
fi

echo "✓ PostgreSQL 运行中"
echo ""

# 检测 PostgreSQL 超级用户和连接方式
# macOS Homebrew 安装的 PostgreSQL 默认使用当前系统用户作为超级用户
CURRENT_USER=$(whoami)
PSQL_USER=""
PSQL_HOST=""
PSQL_CMD=""

echo "检测 PostgreSQL 连接方式..."

# 方法1: 尝试不指定用户，连接到 postgres 数据库（socket连接）
if psql -d postgres -c "SELECT 1;" &> /dev/null 2>&1; then
    PSQL_CMD="psql -d postgres"
    ACTUAL_USER=$(psql -d postgres -c "SELECT current_user;" -t 2>/dev/null | xargs)
    echo "✓ 使用默认 socket 连接（实际用户: $ACTUAL_USER，数据库: postgres）"
# 方法2: 尝试 TCP/IP 连接（localhost，连接到 postgres 数据库）
elif psql -h localhost -d postgres -c "SELECT 1;" &> /dev/null 2>&1; then
    PSQL_CMD="psql -h localhost -d postgres"
    ACTUAL_USER=$(psql -h localhost -d postgres -c "SELECT current_user;" -t 2>/dev/null | xargs)
    echo "✓ 使用 TCP/IP 连接（实际用户: $ACTUAL_USER，数据库: postgres）"
# 方法3: 尝试使用当前系统用户（socket，连接到 postgres 数据库）
elif psql -U "$CURRENT_USER" -d postgres -c "SELECT 1;" &> /dev/null 2>&1; then
    PSQL_CMD="psql -U $CURRENT_USER -d postgres"
    echo "✓ 使用 socket 连接（用户: $CURRENT_USER，数据库: postgres）"
# 方法4: 尝试使用当前系统用户（TCP/IP，连接到 postgres 数据库）
elif psql -h localhost -U "$CURRENT_USER" -d postgres -c "SELECT 1;" &> /dev/null 2>&1; then
    PSQL_CMD="psql -h localhost -U $CURRENT_USER -d postgres"
    echo "✓ 使用 TCP/IP 连接（用户: $CURRENT_USER，数据库: postgres）"
# 方法5: 尝试 postgres 用户（socket，连接到 postgres 数据库）
elif psql -U postgres -d postgres -c "SELECT 1;" &> /dev/null 2>&1; then
    PSQL_CMD="psql -U postgres -d postgres"
    echo "✓ 使用 socket 连接（用户: postgres，数据库: postgres）"
# 方法6: 尝试 postgres 用户（TCP/IP，连接到 postgres 数据库）
elif psql -h localhost -U postgres -d postgres -c "SELECT 1;" &> /dev/null 2>&1; then
    PSQL_CMD="psql -h localhost -U postgres -d postgres"
    echo "✓ 使用 TCP/IP 连接（用户: postgres，数据库: postgres）"
fi

# 如果还是失败，提供手动指导
if [ -z "$PSQL_CMD" ]; then
    echo ""
    echo "✗ 无法自动连接到 PostgreSQL"
    echo ""
    echo "可能的原因："
    echo "  1. Socket 连接权限问题（macOS 常见）"
    echo "  2. 需要密码认证"
    echo "  3. PostgreSQL 配置限制"
    echo ""
    echo "请手动测试以下连接方式："
    echo ""
    echo "方法1: TCP/IP 连接（推荐，绕过 socket 权限问题）"
    echo "  psql -h localhost -d postgres"
    echo ""
    echo "方法2: 使用当前系统用户"
    echo "  psql -h localhost -U $CURRENT_USER -d postgres"
    echo ""
    echo "方法3: 直接连接（如果权限允许）"
    echo "  psql -d postgres"
    echo ""
    echo "注意: 必须指定数据库名（通常是 postgres），否则会尝试连接名为 '$CURRENT_USER' 的数据库"
    echo ""
    echo "如果连接成功，手动执行以下 SQL："
    echo "  CREATE USER datarisk WITH PASSWORD 'datarisk123';"
    echo "  CREATE DATABASE datarisk OWNER datarisk;"
    echo "  GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;"
    echo "  \\q"
    echo ""
    echo "或者创建一个临时脚本执行："
    echo "  echo \"CREATE USER datarisk WITH PASSWORD 'datarisk123';\" | psql -h localhost -d postgres"
    echo "  echo \"CREATE DATABASE datarisk OWNER datarisk;\" | psql -h localhost -d postgres"
    echo "  echo \"GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;\" | psql -h localhost -d postgres"
    echo ""
    exit 1
fi

# 验证连接
echo "验证连接..."
if $PSQL_CMD -c "SELECT 1;" &> /dev/null 2>&1; then
    ACTUAL_USER=$($PSQL_CMD -c "SELECT current_user;" -t 2>/dev/null | xargs)
    echo "✓ PostgreSQL 连接成功（使用用户: $ACTUAL_USER）"
else
    echo "✗ 连接验证失败"
    exit 1
fi

echo ""

# 创建用户
echo "创建数据库用户 'datarisk'..."
CREATE_USER_OUTPUT=$($PSQL_CMD -c "CREATE USER datarisk WITH PASSWORD 'datarisk123';" 2>&1)
CREATE_USER_EXIT=$?

if [ $CREATE_USER_EXIT -eq 0 ]; then
    echo "✓ 用户创建成功"
elif echo "$CREATE_USER_OUTPUT" | grep -q "already exists"; then
    echo "⚠ 用户已存在，跳过创建"
else
    echo "✗ 创建用户失败:"
    echo "$CREATE_USER_OUTPUT"
    echo ""
    echo "请检查错误信息并手动创建用户"
    exit 1
fi

# 创建数据库
echo "创建数据库 'datarisk'..."
CREATE_DB_OUTPUT=$($PSQL_CMD -c "CREATE DATABASE datarisk OWNER datarisk;" 2>&1)
CREATE_DB_EXIT=$?

if [ $CREATE_DB_EXIT -eq 0 ]; then
    echo "✓ 数据库创建成功"
elif echo "$CREATE_DB_OUTPUT" | grep -q "already exists"; then
    echo "⚠ 数据库已存在，跳过创建"
else
    echo "✗ 创建数据库失败:"
    echo "$CREATE_DB_OUTPUT"
    echo ""
    echo "请检查错误信息并手动创建数据库"
    exit 1
fi

# 授权
echo "设置权限..."
$PSQL_CMD -c "GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;" 2>&1 > /dev/null || true

# 验证
echo "验证数据库连接..."
if psql -h localhost -U datarisk -d datarisk -c "SELECT 1;" &> /dev/null 2>&1; then
    echo "✓ 数据库连接验证成功"
elif psql -U datarisk -d datarisk -c "SELECT 1;" &> /dev/null 2>&1; then
    echo "✓ 数据库连接验证成功"
else
    echo "⚠ 数据库连接验证失败，但用户和数据库已创建"
    echo "  这可能是正常的，如果后续步骤失败，请检查权限设置"
    echo "  可以尝试: psql -h localhost -U datarisk -d datarisk -c 'SELECT 1;'"
fi

echo ""
echo "=========================================="
echo "✓ 数据库初始化完成！"
echo "=========================================="
echo ""
echo "现在可以运行: make init-test-data"
