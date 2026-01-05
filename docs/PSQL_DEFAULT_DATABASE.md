# PostgreSQL 默认数据库问题

## 问题：database "yue" does not exist

当直接运行 `psql` 时，PostgreSQL 会尝试连接到与当前用户名同名的数据库。如果该数据库不存在，就会出现这个错误。

## 原因

PostgreSQL 的默认行为：
- 如果不指定数据库名（`-d` 参数），会尝试连接到与当前用户名同名的数据库
- 例如，如果当前用户是 `yue`，会尝试连接数据库 `yue`
- 如果该数据库不存在，连接失败

## 解决方案

### 方法1: 指定数据库名（推荐）

连接到默认的 `postgres` 数据库：

```bash
# Socket 连接
psql -d postgres

# TCP/IP 连接
psql -h localhost -d postgres
```

### 方法2: 创建与用户名同名的数据库

如果确实需要与用户名同名的数据库：

```bash
# 先连接到 postgres 数据库
psql -d postgres

# 创建数据库
CREATE DATABASE yue;

# 退出
\q

# 现在可以直接运行 psql
psql
```

### 方法3: 设置环境变量

设置 `PGDATABASE` 环境变量：

```bash
export PGDATABASE=postgres
psql
```

或在 `~/.bashrc` 或 `~/.zshrc` 中添加：

```bash
export PGDATABASE=postgres
```

## 常用连接方式

```bash
# 1. Socket 连接，连接到 postgres 数据库
psql -d postgres

# 2. TCP/IP 连接，连接到 postgres 数据库
psql -h localhost -d postgres

# 3. 指定用户和数据库
psql -U yue -d postgres

# 4. TCP/IP 连接，指定用户和数据库
psql -h localhost -U yue -d postgres
```

## 验证连接

```bash
# 连接到 postgres 数据库并查看当前用户
psql -d postgres -c "SELECT current_user, current_database();"
```

## 相关文档

- [修复 PostgreSQL 连接问题](FIX_PSQL_CONNECTION.md)
- [数据库初始化指南](INIT_DATABASE.md)







