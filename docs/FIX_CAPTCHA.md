# 修复验证码加载失败

## 问题排查

如果验证码加载失败，请按以下步骤排查：

### 1. 检查后端服务是否运行

```bash
# 检查 system-config 服务（端口 8007）
curl http://localhost:8007/api/auth/captcha

# 检查 API 网关（端口 8000）
curl http://localhost:8000/api/auth/captcha
```

### 2. 检查 Pillow 是否安装

验证码生成需要 Pillow 库：

```bash
# 检查是否安装
python3 -c "import PIL; print('Pillow已安装')"

# 如果未安装，安装 Pillow
pip3 install Pillow
# 或
pip install Pillow
```

### 3. 检查浏览器控制台

打开浏览器开发者工具（F12），查看：
- Network 标签：检查 `/api/auth/captcha` 请求的状态
- Console 标签：查看是否有错误信息

### 4. 检查 CORS 配置

确保 API 网关的 CORS 配置允许图片请求。

### 5. 手动测试验证码 API

```bash
# 测试验证码接口
curl -v http://localhost:8000/api/auth/captcha -o captcha.png

# 检查响应头
curl -I http://localhost:8000/api/auth/captcha
```

应该看到：
- `Content-Type: image/png`
- `X-Captcha-Id: <验证码ID>`

## 常见错误

### 错误1: Pillow 未安装

**错误信息**: `验证码生成失败，请安装Pillow`

**解决**:
```bash
pip3 install Pillow
```

### 错误2: 服务未启动

**错误信息**: `Failed to fetch` 或 `Network error`

**解决**:
```bash
# 确保 system-config 服务运行在端口 8007
cd backend/system-config
uvicorn main:app --reload --port 8007

# 确保 API 网关运行在端口 8000
cd backend/api-gateway
uvicorn main:app --reload --port 8000
```

### 错误3: CORS 问题

**错误信息**: `CORS policy` 相关错误

**解决**: 检查 `backend/api-gateway/main.py` 中的 CORS 配置

### 错误4: 验证码ID未传递

**错误信息**: 验证码显示但登录时提示验证码错误

**解决**: 检查 API 网关是否正确转发 `X-Captcha-Id` 响应头

## 临时解决方案

如果验证码功能暂时无法使用，可以临时禁用验证码验证：

1. 修改 `backend/system-config/main.py` 中的登录函数
2. 注释掉验证码验证部分
3. 重新启动服务

**注意**: 这只是临时方案，生产环境必须启用验证码。

## 验证修复

修复后，验证以下内容：

1. 打开登录页面，验证码应该正常显示
2. 点击验证码图片，应该刷新验证码
3. 输入验证码后登录，应该成功

## 相关文档

- [系统配置模块](SYSTEM_CONFIG.md)
- [操作手册](OPERATION_MANUAL.md)







