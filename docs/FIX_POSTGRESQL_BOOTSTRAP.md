# 修复 PostgreSQL Bootstrap 失败问题

## 问题描述

运行 `brew services start postgresql@14` 时出现：
```
Bootstrap failed: 5: Input/output error
Error: Failure while executing; `/bin/launchctl bootstrap gui/501 /Users/yue/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist` exited with 5.
```

## 快速修复（推荐）

### 方法1: 使用修复脚本

```bash
make fix-postgresql
```

### 方法2: 手动修复（如果脚本失败）

#### 步骤1: 停止服务

```bash
brew services stop postgresql@14
```

#### 步骤2: 清理 LaunchAgent

```bash
# 卸载 LaunchAgent
launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist 2>/dev/null || true

# 删除损坏的 plist 文件
rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist
```

如果遇到权限问题，可能需要：
```bash
sudo rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist
```

#### 步骤3: 重新启动

```bash
brew services start postgresql@14
```

### 方法3: 手动启动（如果 brew services 持续失败）

如果上述方法仍然失败，可以手动启动 PostgreSQL：

```bash
# 查找数据目录
brew info postgresql@14

# 通常数据目录在以下位置之一：
# - /opt/homebrew/var/postgresql@14 (Apple Silicon Mac)
# - /usr/local/var/postgresql@14 (Intel Mac)

# 手动启动
# Apple Silicon:
pg_ctl -D /opt/homebrew/var/postgresql@14 start

# Intel:
pg_ctl -D /usr/local/var/postgresql@14 start
```

### 方法4: 重新初始化数据库（最后手段）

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

## 验证修复

```bash
# 检查 PostgreSQL 是否运行
pg_isready

# 或连接测试
psql -U postgres -c "SELECT 1;"
```

## 常见问题

### Q: 仍然出现权限错误

A: 尝试使用 sudo：
```bash
sudo launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist
sudo rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist
```

### Q: 找不到数据目录

A: 使用以下命令查找：
```bash
brew info postgresql@14 | grep -i "data"
# 或
find /opt/homebrew /usr/local -name "postgresql@14" -type d 2>/dev/null
```

### Q: 手动启动后如何设置开机自启？

A: 可以创建一个简单的启动脚本，或使用 launchd 配置。

## 预防措施

1. 定期备份数据库
2. 避免强制终止 PostgreSQL 进程
3. 保持 Homebrew 更新

## 如果所有方法都失败

可以考虑：
1. 重新安装 PostgreSQL: `brew reinstall postgresql@14`
2. 使用官方安装包: https://www.postgresql.org/download/macosx/
3. 使用 Docker 运行 PostgreSQL（如果已安装 Docker）







