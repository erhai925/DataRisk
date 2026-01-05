# Homebrew 国内安装指南

如果遇到网络连接问题（如 `Connection reset by peer` 或 `Failed to download resource`），可以使用国内镜像源安装和配置 Homebrew。

## 快速配置（推荐）

如果已经安装了 Homebrew，但遇到下载失败问题，运行：

```bash
cd /Users/yue/CursorTest/DataRisk
./scripts/configure-homebrew-mirror.sh
```

这个脚本会自动配置 Homebrew 使用国内镜像，解决下载问题。

## 方式1: 使用国内镜像安装 Homebrew

### 使用清华大学镜像

```bash
# 设置镜像变量
export HOMEBREW_BREW_GIT_REMOTE="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git"
export HOMEBREW_CORE_GIT_REMOTE="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git"

# 安装 Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 使用中科大镜像

```bash
# 设置镜像变量
export HOMEBREW_BREW_GIT_REMOTE="https://mirrors.ustc.edu.cn/brew.git"
export HOMEBREW_CORE_GIT_REMOTE="https://mirrors.ustc.edu.cn/homebrew-core.git"

# 安装 Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 使用阿里云镜像

```bash
# 设置镜像变量
export HOMEBREW_BREW_GIT_REMOTE="https://mirrors.aliyun.com/homebrew/brew.git"
export HOMEBREW_CORE_GIT_REMOTE="https://mirrors.aliyun.com/homebrew/homebrew-core.git"

# 安装 Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

## 方式2: 配置现有 Homebrew 使用国内镜像

如果已经安装了 Homebrew，可以配置使用国内镜像：

### 清华大学镜像（推荐）

```bash
# 替换 Homebrew 源
git -C "$(brew --repo)" remote set-url origin https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git
git -C "$(brew --repo homebrew/core)" remote set-url origin https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git

# 替换 Homebrew-bottles 源（二进制包，解决下载失败问题）
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.zshrc
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.bash_profile

# 配置 API 镜像（解决 formulae.brew.sh 下载失败问题）
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api' >> ~/.zshrc
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api' >> ~/.bash_profile

# 立即生效
source ~/.zshrc  # 如果使用 zsh
# 或
source ~/.bash_profile  # 如果使用 bash

# 更新 Homebrew
brew update
```

**重要**: 
- 配置 bottle 镜像可以解决 `Failed to download resource` 错误
- 配置 API 镜像可以解决 `Failed to download formula.jws.json` 错误

### 中科大镜像

```bash
# 替换 Homebrew 源
git -C "$(brew --repo)" remote set-url origin https://mirrors.ustc.edu.cn/brew.git
git -C "$(brew --repo homebrew/core)" remote set-url origin https://mirrors.ustc.edu.cn/homebrew-core.git

# 替换 Homebrew-bottles 源（二进制包，解决下载失败问题）
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.ustc.edu.cn/homebrew-bottles' >> ~/.zshrc
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.ustc.edu.cn/homebrew-bottles' >> ~/.bash_profile

# 立即生效
source ~/.zshrc  # 如果使用 zsh
# 或
source ~/.bash_profile  # 如果使用 bash

# 更新 Homebrew
brew update
```

### 阿里云镜像

```bash
# 替换 Homebrew 源
git -C "$(brew --repo)" remote set-url origin https://mirrors.aliyun.com/homebrew/brew.git
git -C "$(brew --repo homebrew/core)" remote set-url origin https://mirrors.aliyun.com/homebrew/homebrew-core.git

# 替换 Homebrew-bottles 源（二进制包，解决下载失败问题）
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.aliyun.com/homebrew/homebrew-bottles' >> ~/.zshrc
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.aliyun.com/homebrew/homebrew-bottles' >> ~/.bash_profile

# 立即生效
source ~/.zshrc  # 如果使用 zsh
# 或
source ~/.bash_profile  # 如果使用 bash

# 更新 Homebrew
brew update
```

## 方式3: 不使用 Homebrew，直接安装服务

如果网络问题持续，可以直接使用官方安装包：

### PostgreSQL

1. 访问: https://www.postgresql.org/download/macosx/
2. 下载 PostgreSQL 14 安装包
3. 运行安装程序
4. 记住安装时设置的密码

启动服务：
```bash
# 查找 PostgreSQL 安装路径
which psql

# 启动服务（根据安装路径调整）
pg_ctl -D /usr/local/var/postgres start
```

### Redis

从源码编译安装：

```bash
# 下载 Redis
curl -O https://download.redis.io/redis-stable.tar.gz

# 解压
tar xvzf redis-stable.tar.gz
cd redis-stable

# 编译
make

# 安装
sudo make install

# 启动
redis-server
```

或使用预编译版本：
- 访问: https://redis.io/download

### RabbitMQ

1. 访问: https://www.rabbitmq.com/download.html
2. 下载 macOS 安装包
3. 按照安装说明操作

## 验证安装

```bash
# 检查 PostgreSQL
psql --version

# 检查 Redis
redis-cli --version

# 检查 RabbitMQ
rabbitmqctl version
```

## 恢复 Homebrew 官方源（如果需要）

```bash
git -C "$(brew --repo)" remote set-url origin https://github.com/Homebrew/brew.git
git -C "$(brew --repo homebrew/core)" remote set-url origin https://github.com/Homebrew/homebrew-core.git
unset HOMEBREW_BOTTLE_DOMAIN
```

## 常见问题

### 问题: Failed to download resource (下载失败)

**症状**: 安装软件时出现 `Error: Failed to download resource "xxx"` 错误

**解决方案**: 配置 bottle 镜像源（二进制包镜像）

```bash
# 使用清华大学镜像（推荐）
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.zshrc
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.bash_profile
source ~/.zshrc  # 或 source ~/.bash_profile

# 使用中科大镜像
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.ustc.edu.cn/homebrew-bottles' >> ~/.zshrc
source ~/.zshrc

# 使用阿里云镜像
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.aliyun.com/homebrew/homebrew-bottles' >> ~/.zshrc
source ~/.zshrc
```

**验证配置**:
```bash
echo $HOMEBREW_BOTTLE_DOMAIN
# 应该显示镜像地址
```

**然后重新安装**:
```bash
brew install postgresql@14 redis rabbitmq
```

### 问题: Failed to download formula.jws.json (API 下载失败)

**症状**: 运行 `brew update` 或 `brew install` 时出现 `Error: Failed to download https://formulae.brew.sh/api/formula.jws.json` 错误

**解决方案**: 配置 API 镜像源

```bash
# 使用清华大学镜像（推荐）
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api' >> ~/.zshrc
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api' >> ~/.bash_profile
source ~/.zshrc  # 或 source ~/.bash_profile

# 使用中科大镜像
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.ustc.edu.cn/homebrew-bottles/api' >> ~/.zshrc
source ~/.zshrc

# 使用阿里云镜像
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.aliyun.com/homebrew/homebrew-bottles/api' >> ~/.zshrc
source ~/.zshrc
```

**验证配置**:
```bash
echo $HOMEBREW_API_DOMAIN
# 应该显示镜像地址
```

**然后重新运行**:
```bash
brew update
brew install postgresql@14 redis rabbitmq
```

**一键配置所有镜像**（推荐）:
```bash
./scripts/configure-homebrew-mirror.sh
```

### 问题: 安装过程中断

如果安装过程中断，可以：

1. 清理部分安装：
```bash
sudo rm -rf /opt/homebrew  # Apple Silicon Mac
# 或
sudo rm -rf /usr/local/Homebrew  # Intel Mac
```

2. 重新使用镜像安装

### 问题: 镜像源也连接失败

可以尝试：
1. 使用 VPN 或代理
2. 直接使用官方安装包（见方式3）
3. 使用其他包管理器（如 MacPorts）

### 问题: 某些软件仍然下载失败（如 wxwidgets）

如果配置了镜像后仍然失败，可以：

1. **清除缓存后重试**：
```bash
brew cleanup
rm -rf ~/Library/Caches/Homebrew
brew update
brew install postgresql@14 redis rabbitmq
```

2. **使用源码编译**（不使用预编译包）：
```bash
# 单个包使用源码编译
brew install --build-from-source postgresql@14

# 或全局设置（会很慢）
export HOMEBREW_BUILD_FROM_SOURCE=1
brew install postgresql@14 redis rabbitmq
```

3. **跳过可选依赖**：
```bash
# 如果 wxwidgets 是可选依赖，可以跳过
brew install postgresql@14 redis
# RabbitMQ 可以稍后安装或使用其他方式
```

4. **只安装必需的服务**：
```bash
# PostgreSQL 和 Redis 是必需的
brew install postgresql@14 redis

# RabbitMQ 是可选的，如果安装困难可以暂时跳过
# 项目可以在没有 RabbitMQ 的情况下运行（异步任务功能会受限）
```

5. **手动下载并安装**：
```bash
# 查看下载链接
brew fetch wxwidgets@3.2

# 手动下载文件
# 使用浏览器或 wget/curl 下载到缓存目录
# 缓存目录: ~/Library/Caches/Homebrew/downloads/

# 重新安装
brew install wxwidgets@3.2
```

6. **使用代理**（如果有）：
```bash
export http_proxy=http://your-proxy:port
export https_proxy=http://your-proxy:port
brew install postgresql@14 redis rabbitmq
```

