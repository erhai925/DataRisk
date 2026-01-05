# PostgreSQL Bootstrap 失败 - 快速修复

## 问题
```
Bootstrap failed: 5: Input/output error
Error: Failure while executing; `/bin/launchctl bootstrap gui/501 /Users/yue/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist` exited with 5.
```

## 立即执行以下命令

### 步骤1: 停止服务并清理
```bash
brew services stop postgresql@14
launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist 2>/dev/null || true
rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist
```

如果 `rm` 命令失败（权限问题），使用：
```bash
sudo rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist
```

### 步骤2: 重新启动
```bash
brew services start postgresql@14
```

### 步骤3: 如果仍然失败，手动启动

```bash
# 查找数据目录
brew info postgresql@14

# 手动启动（根据您的 Mac 类型选择）
# Apple Silicon:
pg_ctl -D /opt/homebrew/var/postgresql@14 start

# Intel:
pg_ctl -D /usr/local/var/postgresql@14 start
```

### 步骤4: 验证
```bash
pg_isready
```

## 一键命令（复制粘贴执行）

```bash
brew services stop postgresql@14 && \
launchctl unload ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist 2>/dev/null || true && \
rm -f ~/Library/LaunchAgents/homebrew.mxcl.postgresql@14.plist && \
brew services start postgresql@14
```

如果仍然失败，手动启动：
```bash
pg_ctl -D /opt/homebrew/var/postgresql@14 start
# 或
pg_ctl -D /usr/local/var/postgresql@14 start
```







