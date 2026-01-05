# 测试数据初始化指南

## 概述

系统需要初始化测试数据才能正常显示内容。测试数据包括：
- 基础数据：用户、组织
- 评估数据：评估目标、评估项目、评估范围、评估团队、评估方案
- 风险数据：风险项、风险分析
- 资产数据：数据资产
- 报告数据：评估报告
- 处置数据：处置建议、处置任务

## 快速初始化

### 方法1: 使用 Makefile（推荐）

```bash
# 1. 初始化基础数据（用户、组织）
make init-test-data

# 2. 初始化完整测试数据（所有模块）
make init-full-test-data
```

### 方法2: 直接运行脚本

```bash
# 1. 初始化基础数据
python3 scripts/init_test_data.py

# 2. 初始化完整测试数据
python3 scripts/init_full_test_data.py
```

## 检查测试数据

运行以下命令检查测试数据是否已初始化：

```bash
make check-test-data
```

或直接运行：

```bash
python3 scripts/check-test_data.py
```

## 默认登录账号

初始化测试数据后，可以使用以下账号登录：

- **管理员账号**
  - 用户名: `admin`
  - 密码: `admin123`
  - 角色: 管理员

- **普通用户账号**
  - 用户名: `zhangsan`
  - 密码: `12345678`
  - 角色: 普通用户

## 数据初始化顺序

**重要：** 必须按照以下顺序初始化数据：

1. **基础数据** (`make init-test-data`)
   - 创建测试组织
   - 创建测试用户（admin, zhangsan 等）

2. **完整测试数据** (`make init-full-test-data`)
   - 创建评估目标
   - 创建评估项目
   - 创建评估范围、团队、方案
   - 创建风险项和风险分析
   - 创建数据资产
   - 创建报告
   - 创建处置建议和任务

## 常见问题

### 1. 提示"未找到用户，请先运行: make init-test-data"

**原因：** 没有先初始化基础数据。

**解决：**
```bash
make init-test-data
make init-full-test-data
```

### 2. 数据库连接失败

**原因：** PostgreSQL 服务未启动或配置错误。

**解决：**
```bash
# 检查 PostgreSQL 状态
make check-services

# 启动 PostgreSQL
make start-postgresql

# 初始化数据库
make init-db-user
```

### 3. 表不存在错误

**原因：** 数据库表未创建。

**解决：**
```bash
# 初始化数据库（会自动创建表）
make setup-local
```

### 4. 数据已存在，但页面仍显示空白

**可能原因：**
1. 后端服务未启动
2. API 请求失败
3. 数据序列化问题

**解决：**
```bash
# 1. 检查服务状态
make check-services

# 2. 重启相关服务
make restart-report
make restart-risk-analysis

# 3. 查看浏览器控制台错误
# 打开浏览器开发者工具（F12），查看 Console 和 Network 标签
```

### 5. 重复初始化数据

**说明：** 脚本会自动检查数据是否已存在，已存在的数据不会重复创建。

**如需重新初始化：**
```bash
# 注意：这会保留现有数据，只创建缺失的数据
make init-full-test-data
```

## 数据内容说明

### 评估数据
- 3 个评估目标
- 3 个评估项目（不同状态：草稿、进行中、已完成）
- 每个评估包含：评估范围、评估团队（4人）、评估方案
- 每个评估包含 15 个风险项

### 风险分析数据
- 每个评估对应 1 个风险分析
- 包含风险趋势分析（8个数据点）
- 包含风险矩阵配置
- 包含合规差距分析

### 数据资产
- 20 个数据资产
- 包含不同类型：数据库、文件系统、API、云存储
- 包含不同敏感级别：低、中、高、极高

### 报告数据
- 每个已完成的评估对应 1 个报告
- 报告包含详细内容（Markdown 格式）
- 支持下载为 PDF、Word、MD 格式

### 处置数据
- 10 个处置建议
- 15 个处置任务
- 包含不同优先级和状态

## 验证数据

初始化完成后，可以通过以下方式验证：

1. **登录系统**
   - 使用 `admin` / `admin123` 登录
   - 检查各个模块是否有数据

2. **检查 API**
   ```bash
   # 获取 token（登录后）
   TOKEN="your_token_here"
   
   # 检查评估列表
   curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/assessment-prep/assessments
   
   # 检查报告列表
   curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/report/reports
   ```

3. **查看数据库**
   ```bash
   # 连接数据库
   psql -U datarisk -d datarisk
   
   # 查看表记录数
   SELECT 'assessments' as table_name, COUNT(*) FROM assessments WHERE is_deleted = false
   UNION ALL
   SELECT 'reports', COUNT(*) FROM reports WHERE is_deleted = false
   UNION ALL
   SELECT 'risk_items', COUNT(*) FROM risk_items WHERE is_deleted = false;
   ```

## 下一步

数据初始化完成后，可以：
1. 登录系统查看各个模块
2. 测试各项功能
3. 根据需要修改或添加数据





