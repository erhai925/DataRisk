# PostgreSQL 故障排查指南

## macOS 常见问题

### 问题: Bootstrap failed: 5: Input/output error

**症状**: 
```
Bootstrap failed: 5: Input/output error
Error: Failure while executing; `/bin/launchctl bootstrap gui/501 /Users/yue/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist` exited with 5.
```

**原因**: LaunchAgent 文件损坏或权限问题

**快速修复（推荐）**:

```bash
# 使用自动修复脚本
make fix-postgresql

# 或直接运行
./scripts/fix-postgresql-bootstrap.sh
```

**手动修复**:

#### 方法1: 清理并重新创建 LaunchAgent

```bash
# 1. 停止服务（如果正在运行）
brew services stop postgresql@14

# 2. 卸载 LaunchAgent
launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist 2>/dev/null || true

# 3. 删除旧的 plist 文件
rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist

# 4. 重新启动服务
brew services start postgresql@14
```

#### 方法2: 手动启动 PostgreSQL

如果 brew services 仍然失败，可以手动启动：

```bash
# 查找 PostgreSQL 数据目录
brew info postgresql@14

# 通常数据目录在:
# /opt/homebrew/var/postgresql@14 (Apple Silicon)
# /usr/local/var/postgresql@14 (Intel)

# 手动启动
pg_ctl -D /opt/homebrew/var/postgresql@14 start
# 或
pg_ctl -D /usr/local/var/postgresql@14 start
```

#### 方法3: 检查并修复数据目录权限

```bash
# 检查数据目录
ls -la /opt/homebrew/var/postgresql@14
# 或
ls -la /usr/local/var/postgresql@14

# 修复权限（如果需要）
sudo chown -R $(whoami) /opt/homebrew/var/postgresql@14
# 或
sudo chown -R $(whoami) /usr/local/var/postgresql@14
```

#### 方法4: 重新初始化数据库

如果数据目录损坏：

```bash
# 1. 停止服务
brew services stop postgresql@14

# 2. 备份旧数据（如果有重要数据）
mv /opt/homebrew/var/postgresql@14 /opt/homebrew/var/postgresql@14.backup

# 3. 重新初始化
initdb /opt/homebrew/var/postgresql@14

# 4. 启动服务
brew services start postgresql@14
```

### 问题: 端口被占用

**症状**: `Address already in use`

**解决方案**:

```bash
# 查找占用 5432 端口的进程
lsof -i :5432

# 停止占用端口的进程
kill -9 <PID>

# 或修改 PostgreSQL 端口（在 postgresql.conf 中）
```

### 问题: 无法连接到数据库

**症状**: `psql: error: connection to server failed`

**解决方案**:

1. **检查服务是否运行**:
   ```bash
   pg_isready
   # 或
   brew services list | grep postgresql
   ```

2. **检查日志**:
   ```bash
   tail -f /opt/homebrew/var/log/postgresql@14.log
   # 或
   tail -f /usr/local/var/log/postgresql@14.log
   ```

3. **手动启动**:
   ```bash
   pg_ctl -D /opt/homebrew/var/postgresql@14 start
   ```

### 问题: 权限被拒绝

**症状**: `permission denied`

**解决方案**:

```bash
# 修复数据目录权限
sudo chown -R $(whoami) /opt/homebrew/var/postgresql@14
sudo chmod 700 /opt/homebrew/var/postgresql@14
```

## Linux 常见问题

### 问题: 服务无法启动

**解决方案**:

```bash
# 检查服务状态
sudo systemctl status postgresql

# 查看日志
sudo journalctl -u postgresql -f

# 重启服务
sudo systemctl restart postgresql
```

### 问题: 认证失败

**解决方案**:

编辑 PostgreSQL 配置文件:
```bash
sudo nano /etc/postgresql/14/main/pg_hba.conf
```

确保有本地连接配置:
```
local   all             all                                     peer
host    all             all             127.0.0.1/32            md5
```

重启服务:
```bash
sudo systemctl restart postgresql
```

## 验证安装

```bash
# 检查 PostgreSQL 版本
psql --version

# 检查服务状态
pg_isready

# 连接到数据库
psql -U postgres

# 在 PostgreSQL 中执行
SELECT version();
\q
```

## 手动管理 PostgreSQL

### 启动

```bash
# 使用 brew services
brew services start postgresql@14

# 或手动启动
pg_ctl -D /opt/homebrew/var/postgresql@14 start
```

### 停止

```bash
# 使用 brew services
brew services stop postgresql@14

# 或手动停止
pg_ctl -D /opt/homebrew/var/postgresql@14 stop
```

### 重启

```bash
brew services restart postgresql@14
```

## 数据目录位置

- **Apple Silicon Mac**: `/opt/homebrew/var/postgresql@14`
- **Intel Mac**: `/usr/local/var/postgresql@14`
- **Linux**: `/var/lib/postgresql/14/main`

## 配置文件位置

- **macOS (Homebrew)**: `/opt/homebrew/var/postgresql@14/postgresql.conf`
- **Linux**: `/etc/postgresql/14/main/postgresql.conf`

## 日志位置

- **macOS (Homebrew)**: `/opt/homebrew/var/log/postgresql@14.log`
- **Linux**: `/var/log/postgresql/postgresql-14-main.log`

## 下一步

如果 PostgreSQL 成功启动，继续：

```bash
# 初始化项目数据库
./scripts/setup-local.sh
```

