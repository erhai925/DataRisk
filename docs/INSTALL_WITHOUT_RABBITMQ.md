# 不安装 RabbitMQ 的运行指南

如果 RabbitMQ 安装困难（如 wxwidgets 依赖问题），可以暂时不安装 RabbitMQ。项目可以在没有 RabbitMQ 的情况下运行，只是异步任务功能会受限。

## 最小化安装

### 只安装必需的服务

```bash
# 只安装 PostgreSQL 和 Redis
brew install postgresql@14 redis

# 启动服务
brew services start postgresql@14
brew services start redis
```

### 跳过 RabbitMQ

RabbitMQ 主要用于：
- 异步任务处理（如资产扫描、报告生成）
- 消息队列

**不安装 RabbitMQ 的影响**：
- 同步任务仍然可以正常工作
- 异步任务会改为同步执行（可能较慢）
- 大部分功能不受影响

## 配置调整

### 修改配置文件

如果不想安装 RabbitMQ，可以修改配置使其可选：

编辑 `shared/common/config.py` 或 `.env` 文件：

```python
# RabbitMQ 配置（可选）
RABBITMQ_HOST: str = "localhost"
RABBITMQ_PORT: int = 5672
RABBITMQ_USER: str = "datarisk"
RABBITMQ_PASSWORD: str = "datarisk123"
# 添加一个标志表示是否启用
ENABLE_RABBITMQ: bool = False  # 设置为 False 禁用 RabbitMQ
```

### 代码中的处理

在代码中检查 RabbitMQ 是否可用：

```python
try:
    # 尝试连接 RabbitMQ
    # 如果失败，使用同步方式
    pass
except:
    # 使用同步方式执行任务
    pass
```

## 运行项目

```bash
# 1. 初始化数据库
./scripts/setup-local.sh

# 2. 安装依赖
make install

# 3. 启动开发环境
make dev-local
```

## 后续安装 RabbitMQ

如果后续需要安装 RabbitMQ，可以：

1. **使用官方安装包**：
   - 访问: https://www.rabbitmq.com/download.html
   - 下载 macOS 安装包

2. **使用 Docker**（如果已安装 Docker）：
   ```bash
   docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
   ```

3. **解决依赖问题后使用 Homebrew**：
   ```bash
   # 先解决 wxwidgets 问题
   brew install --build-from-source wxwidgets@3.2
   # 然后安装 RabbitMQ
   brew install rabbitmq
   ```

## 验证安装

```bash
# 检查必需服务
psql --version
redis-cli ping

# RabbitMQ 检查（可选）
# rabbitmqctl status  # 如果未安装会失败，这是正常的
```

## 常见问题

### Q: 不安装 RabbitMQ 会影响哪些功能？

A: 主要影响：
- 后台任务执行（会改为同步）
- 批量操作性能
- 报告生成速度

大部分核心功能（评估管理、风险评估、数据分析）不受影响。

### Q: 如何知道项目是否需要 RabbitMQ？

A: 查看日志，如果出现 RabbitMQ 连接错误但功能正常，说明可以不用。如果功能异常，则需要安装。

### Q: 能否稍后安装 RabbitMQ？

A: 可以。安装后重启服务即可，无需修改代码。







