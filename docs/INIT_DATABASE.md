# 数据库初始化指南

## 问题：role "datarisk" does not exist

如果遇到这个错误，说明数据库用户 `datarisk` 还没有创建。

## 解决步骤

### 步骤1: 确保 PostgreSQL 正在运行

```bash
# 检查 PostgreSQL 状态
pg_isready

# 如果未运行，启动 PostgreSQL
make start-postgresql
# 或
make init-postgresql
```

### 步骤2: 创建数据库用户和数据库

```bash
make init-db-user
```

或直接运行：

```bash
./scripts/init-db-user.sh
```

这个脚本会：
1. 检查 PostgreSQL 是否运行
2. 测试 PostgreSQL 连接
3. 创建用户 `datarisk`
4. 创建数据库 `datarisk`
5. 设置权限

### 步骤3: 初始化测试数据

```bash
make init-test-data
```

## 手动创建（如果脚本失败）

如果自动脚本失败，可以手动创建：

**注意**: 在 macOS 上，Homebrew 安装的 PostgreSQL 默认使用当前系统用户作为超级用户，而不是 `postgres`。

```bash
# 1. 连接到 PostgreSQL（使用当前系统用户）
psql
# 或明确指定
psql -U $(whoami)

# 2. 在 psql 中执行以下命令：
CREATE USER datarisk WITH PASSWORD 'datarisk123';
CREATE DATABASE datarisk OWNER datarisk;
GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;

# 3. 退出
\q
```

如果 `psql -U postgres` 失败，说明没有 `postgres` 用户，请使用当前系统用户。详见 [PostgreSQL 用户说明](POSTGRESQL_USER.md)。

## 验证

创建完成后，验证连接：

```bash
# 测试连接
psql -U datarisk -d datarisk -c "SELECT 1;"
```

如果成功，应该看到：
```
 ?column? 
----------
        1
(1 row)
```

## 常见问题

### 1. PostgreSQL 未运行

**错误**: `pg_isready: no response`

**解决**:
```bash
# macOS
brew services start postgresql@14

# Linux
sudo systemctl start postgresql
```

### 2. 连接被拒绝

**错误**: `connection to server on socket "/tmp/.s.PGSQL.5432" failed`

**解决**:
- 检查 PostgreSQL 是否运行
- 检查 socket 文件权限
- 尝试使用 TCP/IP 连接：`psql -h localhost -U postgres`

### 3. 权限不足

**错误**: `permission denied`

**解决**:
- 确保使用 `postgres` 用户连接
- 检查 PostgreSQL 配置（`pg_hba.conf`）
- 可能需要使用 `sudo` 或切换到 postgres 用户

### 4. 用户已存在

**错误**: `role "datarisk" already exists`

**解决**:
- 这是正常的，说明用户已创建
- 可以继续下一步：`make init-test-data`

### 5. 数据库已存在

**错误**: `database "datarisk" already exists`

**解决**:
- 这是正常的，说明数据库已创建
- 可以继续下一步：`make init-test-data`

## 完整初始化流程

```bash
# 1. 启动 PostgreSQL
make start-postgresql

# 2. 创建数据库用户和数据库
make init-db-user

# 3. 初始化测试数据
make init-test-data

# 4. 启动开发环境
make dev-local
```

## 重置数据库（如果需要）

如果需要重新开始：

```bash
# 删除数据库和用户
psql -U postgres -c "DROP DATABASE IF EXISTS datarisk;"
psql -U postgres -c "DROP USER IF EXISTS datarisk;"

# 重新创建
make init-db-user
make init-test-data
```

## 获取帮助

如果仍然遇到问题，请查看：
- [PostgreSQL 故障排查](TROUBLESHOOTING_POSTGRESQL.md)
- [操作手册](OPERATION_MANUAL.md)

