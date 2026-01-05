# PostgreSQL 用户说明

## macOS Homebrew 安装的 PostgreSQL

在 macOS 上使用 Homebrew 安装的 PostgreSQL，默认的超级用户是**当前系统用户**，而不是 `postgres`。

## 如何确定 PostgreSQL 超级用户

### 方法1: 查看当前系统用户

```bash
whoami
```

这个用户通常就是 PostgreSQL 的超级用户。

### 方法2: 测试连接

```bash
# 尝试使用当前用户连接
psql -l

# 或
psql -U $(whoami) -l
```

如果能成功连接，说明当前用户就是超级用户。

### 方法3: 查看 PostgreSQL 配置

```bash
# 查看 PostgreSQL 数据目录
ls -la /opt/homebrew/var/postgresql@14
# 或
ls -la /usr/local/var/postgresql@14

# 查看日志
tail -f /opt/homebrew/var/log/postgresql@14.log
```

## 使用当前用户创建数据库

如果当前用户是 `yue`，则使用：

```bash
# 连接到 PostgreSQL（使用当前用户）
psql

# 或明确指定用户
psql -U yue

# 创建用户和数据库
CREATE USER datarisk WITH PASSWORD 'datarisk123';
CREATE DATABASE datarisk OWNER datarisk;
GRANT ALL PRIVILEGES ON DATABASE datarisk TO datarisk;
\q
```

## 创建 postgres 用户（可选）

如果你想使用 `postgres` 用户，可以创建它：

```bash
# 使用当前超级用户连接
psql

# 创建 postgres 用户
CREATE USER postgres WITH SUPERUSER CREATEDB CREATEROLE PASSWORD 'postgres';

# 然后就可以使用 postgres 用户了
\q
psql -U postgres
```

## 自动检测脚本

项目中的 `init-db-user.sh` 脚本会自动检测可用的 PostgreSQL 用户：

1. 首先尝试 `postgres` 用户
2. 如果失败，尝试当前系统用户
3. 显示检测到的用户并继续执行

运行：

```bash
make init-db-user
```

脚本会自动使用正确的用户创建数据库。

## 常见问题

### Q: 为什么不能使用 postgres 用户？

A: 在 macOS Homebrew 安装的 PostgreSQL 中，默认没有 `postgres` 用户，而是使用当前系统用户作为超级用户。这是 Homebrew 的设计选择。

### Q: 如何切换到 postgres 用户？

A: 可以创建 postgres 用户（见上方），或者继续使用当前系统用户。两种方式都可以正常工作。

### Q: 生产环境应该使用什么用户？

A: 生产环境建议：
1. 创建专门的数据库用户（如 `datarisk`）
2. 不要使用超级用户运行应用
3. 为应用用户分配最小必要权限

## 相关文档

- [数据库初始化指南](INIT_DATABASE.md)
- [PostgreSQL 故障排查](TROUBLESHOOTING_POSTGRESQL.md)







