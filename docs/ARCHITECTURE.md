# 系统架构设计文档

## 1. 架构概述

数据安全风险评估管理平台采用微服务架构，基于《GB/T 45577-2025 数据安全风险评估方法》国家标准设计。

### 1.1 架构原则

- **微服务化**: 按业务领域划分服务，独立部署和扩展
- **前后端分离**: 前端React + 后端FastAPI
- **异步处理**: 使用消息队列处理耗时任务
- **数据安全**: 全链路加密，审计日志完整

### 1.2 技术栈

**后端:**
- Python 3.10+
- FastAPI (Web框架)
- SQLAlchemy (ORM)
- PostgreSQL (主数据库)
- Redis (缓存)
- RabbitMQ (消息队列)

**前端:**
- React 18
- TypeScript
- Ant Design (UI组件库)
- ECharts (数据可视化)
- Vite (构建工具)

**基础设施:**
- Docker & Docker Compose
- Nginx (反向代理)

## 2. 服务架构

### 2.1 服务列表

1. **API Gateway** (端口: 8000)
   - 统一入口
   - 路由转发
   - 认证授权
   - 限流熔断

2. **Assessment Preparation Service** (端口: 8001)
   - 评估目标管理
   - 评估范围配置
   - 评估团队管理
   - 评估方案管理

3. **Risk Assessment Service** (端口: 8002)
   - 数据安全管理评估
   - 数据处理活动安全评估
   - 数据安全技术评估
   - 个人信息保护评估

4. **Tech Detection Service** (端口: 8003)
   - 数据资产发现
   - 合规性扫描
   - 敏感数据检测
   - 安全控制验证

5. **Risk Analysis Service** (端口: 8004)
   - 风险量化分析
   - 风险关联分析
   - 合规差距分析
   - 风险趋势分析

6. **Risk Disposal Service** (端口: 8005)
   - 处置建议管理
   - 整改任务管理
   - 残余风险评估
   - 次生风险预警

7. **Report Service** (端口: 8006)
   - 报告模板管理
   - 报告生成
   - 报告可视化
   - 报告导出

### 2.2 数据流

```
前端请求 -> API Gateway -> 业务服务 -> 数据库
                |              |
                |              -> 消息队列 -> 后台任务
                |
                -> Redis缓存
```

## 3. 数据库设计

### 3.1 核心表结构

- **用户与组织**: users, organizations
- **评估管理**: assessments, assessment_targets, assessment_scopes, assessment_teams, assessment_plans
- **风险评估**: risk_items, security_management_assessments, data_processing_activity_assessments, etc.
- **技术检测**: data_assets, scan_records, compliance_checks, sensitive_data, vulnerabilities
- **风险分析**: risk_analyses, risk_item_analyses, risk_relationships, compliance_gap_analyses
- **风险处置**: disposal_suggestions, disposal_tasks, residual_risk_assessments, secondary_risks
- **报告管理**: reports, report_templates, report_visualizations

### 3.2 数据关系

- 评估(Assessment) 1:N 风险评估项(RiskItem)
- 评估(Assessment) 1:1 评估范围(AssessmentScope)
- 评估(Assessment) 1:N 评估团队(AssessmentTeam)
- 评估(Assessment) 1:1 评估方案(AssessmentPlan)
- 风险项(RiskItem) 1:N 处置建议(DisposalSuggestion)
- 处置建议(DisposalSuggestion) 1:N 整改任务(DisposalTask)

## 4. 安全设计

### 4.1 认证授权

- JWT Token认证
- 基于角色的访问控制(RBAC)
- API接口权限控制

### 4.2 数据安全

- 敏感数据加密存储
- 数据传输HTTPS
- 数据脱敏处理
- 审计日志完整记录

### 4.3 合规性

- 符合《网络安全法》
- 符合《数据安全法》
- 符合《个人信息保护法》
- 等保三级要求

## 5. 性能优化

### 5.1 缓存策略

- Redis缓存热点数据
- 查询结果缓存
- 报告生成缓存

### 5.2 异步处理

- 资产扫描异步执行
- 报告生成后台任务
- 批量操作异步处理

### 5.3 数据库优化

- 索引优化
- 查询优化
- 连接池管理

## 6. 部署架构

### 6.1 开发环境

```
Docker Compose
├── PostgreSQL
├── Redis
├── RabbitMQ
└── 各微服务
```

### 6.2 生产环境

```
负载均衡器
├── API Gateway (多实例)
├── 业务服务 (多实例)
├── PostgreSQL (主从)
├── Redis (集群)
└── RabbitMQ (集群)
```

## 7. 监控与运维

### 7.1 日志管理

- 集中式日志收集
- 日志级别分级
- 日志轮转策略

### 7.2 监控指标

- 服务健康检查
- 性能指标监控
- 错误率监控
- 资源使用监控

### 7.3 告警机制

- 服务异常告警
- 性能阈值告警
- 安全事件告警







