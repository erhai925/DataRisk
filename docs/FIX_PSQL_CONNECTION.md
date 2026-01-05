# 修复 PostgreSQL 连接问题

## 问题：Operation not permitted

如果遇到 `Operation not permitted` 错误，通常是 macOS 的 socket 连接权限问题。

## 解决方案

### 方法1: 使用 TCP/IP 连接（推荐）

绕过 socket 权限问题，使用 TCP/IP 连接：

```bash
# 使用 TCP/IP 连接（localhost，连接到 postgres 数据库）
psql -h localhost -d postgres

# 或指定用户
psql -h localhost -U $(whoami) -d postgres
```

**重要**: 必须指定数据库名（通常是 `postgres`），否则 PostgreSQL 会尝试连接到与当前用户名同名的数据库（可能不存在）。

### 方法2: 手动创建数据库（如果脚本失败）

如果自动脚本失败，可以手动创建：

```bash
# 1. 连接到 PostgreSQL（使用 TCP/IP，连接到 postgres 数据库）
psql -h localhost -d postgres

# 2. 在 psql 中执行：
CREATE USER datarisk WITH PASSWORD 'datarisk123';
CREATE DATABASE datarisk OWNER datarisk;
GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;

# 3. 退出
\q
```

### 方法3: 使用命令行直接执行

```bash
# 创建用户
echo "CREATE USER datarisk WITH PASSWORD 'datarisk123';" | psql -h localhost -d postgres

# 创建数据库
echo "CREATE DATABASE datarisk OWNER datarisk;" | psql -h localhost -d postgres

# 授权
echo "GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;" | psql -h localhost -d postgres
```

### 方法4: 修复 socket 权限（高级）

如果需要使用 socket 连接，可以尝试：

```bash
# 检查 socket 文件位置
psql -h localhost -c "SHOW unix_socket_directories;"

# 检查权限
ls -la /tmp/.s.PGSQL.5432

# 如果权限不对，可能需要调整 PostgreSQL 配置
```

## 验证连接

创建完成后，验证连接：

```bash
# 使用 TCP/IP 连接验证
psql -h localhost -U datarisk -d datarisk -c "SELECT 1;"

# 或使用 socket（如果权限允许）
psql -U datarisk -d datarisk -c "SELECT 1;"
```

## 更新数据库配置

如果使用 TCP/IP 连接，可能需要更新 `.env` 文件中的 `DATABASE_URL`：

```env
# 使用 TCP/IP 连接
DATABASE_URL=postgresql+asyncpg://datarisk:datarisk123@localhost:5432/datarisk

# 而不是 socket 连接
# DATABASE_URL=postgresql+asyncpg://datarisk:datarisk123@/datarisk
```

## 相关文档

- [数据库初始化指南](INIT_DATABASE.md)
- [PostgreSQL 用户说明](POSTGRESQL_USER.md)
- [PostgreSQL 故障排查](TROUBLESHOOTING_POSTGRESQL.md)

