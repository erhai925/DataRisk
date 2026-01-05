# Homebrew 快速修复指南

如果遇到 Homebrew 下载失败问题，快速修复方法：

## 一键修复（推荐）

```bash
./scripts/configure-homebrew-mirror.sh
```

## 手动快速修复

### 修复 API 下载失败（formula.jws.json）

```bash
# 配置 API 镜像
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api' >> ~/.zshrc
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api' >> ~/.bash_profile
source ~/.zshrc  # 或 source ~/.bash_profile

# 重新运行
brew update
```

### 修复资源下载失败（Failed to download resource）

```bash
# 配置 bottle 镜像
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.zshrc
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.bash_profile
source ~/.zshrc  # 或 source ~/.bash_profile

# 重新安装
brew install postgresql@14 redis rabbitmq
```

### 完整配置（推荐，一次性解决所有问题）

```bash
# 配置所有镜像
git -C "$(brew --repo)" remote set-url origin https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git
git -C "$(brew --repo homebrew/core)" remote set-url origin https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git

echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.zshrc
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.bash_profile
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api' >> ~/.zshrc
echo 'export HOMEBREW_API_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api' >> ~/.bash_profile

source ~/.zshrc  # 或 source ~/.bash_profile
brew update
```

## 验证配置

```bash
echo $HOMEBREW_BOTTLE_DOMAIN
echo $HOMEBREW_API_DOMAIN
```

应该显示镜像地址。

## 如果仍然失败

### 方法1: 清除缓存后重试

```bash
brew cleanup
rm -rf ~/Library/Caches/Homebrew
brew update
brew install postgresql@14 redis rabbitmq
```

### 方法2: 使用源码编译（不使用预编译包）

如果某个包（如 wxwidgets）下载失败，可以跳过预编译包，使用源码编译：

```bash
# 安装特定包时使用源码编译
brew install --build-from-source postgresql@14

# 或者全局设置（不推荐，会很慢）
export HOMEBREW_BUILD_FROM_SOURCE=1
brew install postgresql@14 redis rabbitmq
```

### 方法3: 跳过可选依赖

如果 wxwidgets 是某个可选依赖，可以跳过：

```bash
# 安装时跳过可选依赖
brew install postgresql@14 --without-wxwidgets

# 或者只安装必需的服务
brew install postgresql@14 redis
# RabbitMQ 可以稍后安装或使用其他方式
```

### 方法4: 手动下载并安装

如果某个资源持续下载失败，可以手动下载：

```bash
# 1. 查看下载链接
brew fetch wxwidgets@3.2

# 2. 手动下载文件到缓存目录
# 缓存目录通常在: ~/Library/Caches/Homebrew/downloads/
# 或使用浏览器下载后放到该目录

# 3. 重新安装
brew install wxwidgets@3.2
```

### 方法5: 使用 VPN 或代理

如果网络问题持续，可以：

```bash
# 设置代理（如果有）
export http_proxy=http://your-proxy:port
export https_proxy=http://your-proxy:port

# 然后重新安装
brew install postgresql@14 redis rabbitmq
```

### 方法6: 只安装必需的服务

如果某些依赖安装困难，可以先只安装必需的服务：

```bash
# PostgreSQL 和 Redis 是必需的
brew install postgresql@14 redis

# RabbitMQ 是可选的，可以稍后安装或跳过
# 如果不需要异步任务功能，可以暂时不安装
```

