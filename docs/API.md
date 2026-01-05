# API接口文档

## 1. 认证接口

### 1.1 用户登录

```
POST /api/auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "password"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 1.2 用户登出

```
POST /api/auth/logout
Authorization: Bearer {token}
```

## 2. 评估准备管理接口

### 2.1 创建评估目标

```
POST /api/assessment-prep/assessment-targets
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "2025年度数据安全风险评估",
  "description": "全面评估组织数据安全风险",
  "data_types": ["个人信息", "重要数据"],
  "data_scale": "TB级",
  "data_distribution": "分布式存储",
  "processing_activities": [
    {
      "type": "收集",
      "description": "收集用户个人信息"
    }
  ]
}
```

### 2.2 创建评估

```
POST /api/assessment-prep/assessments
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "2025年度数据安全风险评估",
  "code": "ASSESS-2025-001",
  "target_id": 1,
  "description": "全面评估组织数据安全风险",
  "leader_id": 1
}
```

### 2.3 获取评估列表

```
GET /api/assessment-prep/assessments?skip=0&limit=20&status=in_progress
Authorization: Bearer {token}
```

## 3. 风险评估接口

### 3.1 创建数据安全管理评估

```
POST /api/risk-assessment/security-management-assessments
Authorization: Bearer {token}
Content-Type: application/json

{
  "assessment_id": 1,
  "policy_system_completeness": 0.85,
  "policy_implementation_status": {
    "status": "良好",
    "details": "..."
  },
  ...
}
```

### 3.2 创建风险评估项

```
POST /api/risk-assessment/risk-items
Authorization: Bearer {token}
Content-Type: application/json

{
  "assessment_id": 1,
  "category": "data_security_management",
  "item_name": "安全管理制度不完善",
  "possibility": 0.6,
  "impact": 0.8,
  "risk_score": 0.48,
  "risk_level": "high"
}
```

## 4. 技术检测接口

### 4.1 创建数据资产

```
POST /api/tech-detection/data-assets
Authorization: Bearer {token}
Content-Type: application/json

{
  "asset_name": "生产数据库",
  "asset_type": "database",
  "asset_code": "DB-001",
  "ip_address": "192.168.1.100",
  "port": 5432,
  "database_name": "production_db"
}
```

### 4.2 启动资产扫描

```
POST /api/tech-detection/data-assets/{asset_id}/scan
Authorization: Bearer {token}
Content-Type: application/json

{
  "scan_type": "compliance",
  "scan_options": {
    "standard": "GB/T 45577-2025"
  }
}
```

## 5. 风险分析接口

### 5.1 创建风险分析

```
POST /api/risk-analysis/risk-analyses
Authorization: Bearer {token}
Content-Type: application/json

{
  "assessment_id": 1,
  "analysis_name": "综合风险分析",
  "analysis_type": "comprehensive",
  "risk_matrix_config": {
    "possibility_levels": 5,
    "impact_levels": 5
  }
}
```

### 5.2 创建合规差距分析

```
POST /api/risk-analysis/compliance-gap-analyses
Authorization: Bearer {token}
Content-Type: application/json

{
  "assessment_id": 1,
  "standard_name": "GB/T 45577-2025",
  "standard_version": "2025",
  "gap_items": {
    "items": [
      {
        "requirement": "应建立数据安全管理制度",
        "current_status": "部分建立",
        "gap": "缺少部分制度"
      }
    ]
  }
}
```

## 6. 风险处置接口

### 6.1 创建处置建议

```
POST /api/risk-disposal/disposal-suggestions
Authorization: Bearer {token}
Content-Type: application/json

{
  "suggestion_name": "完善安全管理制度",
  "suggestion_code": "SUGGEST-001",
  "suggestion_type": "policy",
  "description": "建议建立完善的数据安全管理制度体系",
  "disposal_measures": {
    "measures": [
      "制定数据安全管理制度",
      "建立责任制",
      "定期评审更新"
    ]
  },
  "priority": "high",
  "is_standard": true
}
```

### 6.2 创建整改任务

```
POST /api/risk-disposal/disposal-tasks
Authorization: Bearer {token}
Content-Type: application/json

{
  "task_name": "完善安全管理制度",
  "task_code": "TASK-001",
  "suggestion_id": 1,
  "assessment_id": 1,
  "priority": "high",
  "assignee_id": 2,
  "due_date": "2025-02-01T00:00:00"
}
```

## 7. 报告管理接口

### 7.1 创建报告

```
POST /api/report/reports
Authorization: Bearer {token}
Content-Type: application/json

{
  "report_name": "2025年度数据安全风险评估报告",
  "report_code": "REPORT-2025-001",
  "report_type": "assessment_report",
  "template_id": 1,
  "assessment_id": 1
}
```

### 7.2 下载报告

```
GET /api/report/reports/{report_id}/download?format=pdf
Authorization: Bearer {token}
```

## 8. 错误码说明

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 403 | 禁止访问 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 9. 分页参数

所有列表接口支持分页:

```
GET /api/xxx?skip=0&limit=20
```

- skip: 跳过记录数 (默认: 0)
- limit: 返回记录数 (默认: 20, 最大: 100)

## 10. 响应格式

### 成功响应

```json
{
  "id": 1,
  "name": "示例",
  "created_at": "2025-01-01T00:00:00",
  "updated_at": "2025-01-01T00:00:00"
}
```

### 错误响应

```json
{
  "error": "错误类型",
  "message": "错误描述",
  "details": {}
}
```







