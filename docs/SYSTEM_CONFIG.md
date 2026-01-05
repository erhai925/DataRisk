# 系统配置模块使用说明

## 功能概述

系统配置模块提供了用户管理和认证功能，包括：
- 用户登录（带验证码）
- 用户管理（CRUD操作）
- 用户认证和授权

## 快速开始

### 1. 初始化测试数据

首次使用前，需要初始化测试数据：

```bash
make init-test-data
```

或直接运行：

```bash
python3 scripts/init_test_data.py
```

### 2. 启动服务

确保系统配置服务已启动（端口 8007）：

```bash
make dev-local
```

### 3. 登录系统

访问 http://localhost:3000/login

**默认账号**：
- 管理员：`admin` / `admin123`
- 普通用户：`zhangsan` / `12345678`

## 功能说明

### 用户登录

登录页面包含：
- 用户名输入
- 密码输入
- 验证码图片（点击可刷新）
- 验证码输入框

**验证码说明**：
- 验证码为4位数字
- 验证码5分钟有效
- 验证失败后自动刷新验证码

### 用户管理

管理员可以：
- 查看用户列表（分页）
- 创建新用户
- 编辑用户信息
- 删除用户（软删除）
- 查看用户详情

**用户角色**：
- `admin`：管理员，拥有所有权限
- `user`：普通用户，基础权限

**用户状态**：
- `激活`：用户可以正常登录
- `禁用`：用户无法登录

## API 接口

### 认证接口

#### 获取验证码
```
GET /api/auth/captcha
Response Headers:
  X-Captcha-Id: <验证码ID>
Response Body:
  PNG图片
```

#### 用户登录
```
POST /api/auth/login
Content-Type: application/x-www-form-urlencoded

Form Data:
  username: <用户名>
  password: <密码>
  captcha_id: <验证码ID> (Query参数)
  captcha_code: <验证码> (Query参数)

Response:
{
  "access_token": "...",
  "token_type": "bearer"
}
```

#### 获取当前用户信息
```
GET /api/auth/me
Authorization: Bearer <token>

Response:
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  ...
}
```

#### 用户登出
```
POST /api/auth/logout
Authorization: Bearer <token>
```

### 用户管理接口（需要管理员权限）

#### 创建用户
```
POST /api/users
Authorization: Bearer <token>
Content-Type: application/json

{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "12345678",
  "full_name": "新用户",
  "phone": "13800000000",
  "department": "技术部",
  "role": "user"
}
```

#### 获取用户列表
```
GET /api/users?page=1&page_size=20
Authorization: Bearer <token>
```

#### 获取用户详情
```
GET /api/users/{user_id}
Authorization: Bearer <token>
```

#### 更新用户
```
PUT /api/users/{user_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "email": "updated@example.com",
  "full_name": "更新后的姓名",
  ...
}
```

#### 删除用户
```
DELETE /api/users/{user_id}
Authorization: Bearer <token>
```

## 前端使用

### 登录页面

登录页面位于：`frontend/src/pages/Login.tsx`

**功能**：
- 自动加载验证码
- 点击验证码图片刷新
- 登录成功后保存token到localStorage
- 自动跳转到dashboard

### 用户管理页面

用户管理页面位于：`frontend/src/pages/SystemConfig/UserManagement.tsx`

**功能**：
- 用户列表展示（表格）
- 分页功能
- 新建用户（弹窗表单）
- 编辑用户（弹窗表单）
- 删除用户（确认弹窗）

**访问路径**：`/system/users`

## 测试数据

初始化脚本会创建以下测试数据：

### 测试用户

1. **admin** (管理员)
   - 邮箱：admin@example.com
   - 密码：admin123
   - 部门：IT部门

2. **zhangsan** (普通用户)
   - 邮箱：zhangsan@example.com
   - 密码：12345678
   - 部门：安全部门

3. **lisi** (普通用户)
   - 邮箱：lisi@example.com
   - 密码：12345678
   - 部门：合规部门

4. **wangwu** (普通用户)
   - 邮箱：wangwu@example.com
   - 密码：12345678
   - 部门：技术部门

5. **zhaoliu** (普通用户)
   - 邮箱：zhaoliu@example.com
   - 密码：12345678
   - 部门：业务部门

### 测试组织

- 名称：测试组织
- 代码：TEST_ORG_001

## 注意事项

1. **验证码存储**：当前使用内存存储验证码，生产环境应使用Redis
2. **密码安全**：密码使用bcrypt加密存储
3. **Token过期**：默认30分钟，可在配置中修改
4. **权限控制**：用户管理接口需要管理员权限
5. **软删除**：删除用户为软删除，不会真正删除数据

## 故障排查

### 验证码不显示

1. 检查Pillow是否安装：`pip install Pillow`
2. 检查系统字体路径是否正确
3. 查看后端日志

### 登录失败

1. 检查用户名和密码是否正确
2. 检查验证码是否正确
3. 检查用户是否被禁用
4. 查看后端日志

### 用户管理无权限

1. 确认当前用户角色为`admin`
2. 检查token是否有效
3. 重新登录获取新token

## 开发说明

### 添加新功能

1. 在`backend/system-config/main.py`中添加API端点
2. 在`frontend/src/pages/SystemConfig/`中添加前端页面
3. 更新路由配置

### 自定义验证码

修改`generate_captcha_code()`和`generate_captcha_image()`函数：
- 验证码长度
- 验证码类型（数字/字母/混合）
- 图片样式

### 集成Redis

将验证码存储改为Redis：

```python
import redis
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# 存储验证码
redis_client.setex(f"captcha:{captcha_id}", 300, captcha_code)

# 获取验证码
stored_code = redis_client.get(f"captcha:{captcha_id}")
```







