# 修复权限错误：Operation not permitted

## 问题

启动服务时遇到：`[Errno 1] Operation not permitted`

## 可能的原因

1. **macOS 权限限制**：某些端口需要管理员权限
2. **端口被占用**：端口已被其他进程使用
3. **防火墙限制**：macOS 防火墙阻止了端口绑定

## 解决方案

### 方法1: 检查端口占用

```bash
# 检查端口 8007 是否被占用
lsof -i :8007

# 如果被占用，停止进程
kill -9 <PID>
```

### 方法2: 使用不同的端口

如果 8007 端口有问题，可以临时使用其他端口：

```bash
cd backend/system-config
python3 -m uvicorn main:app --reload --port 18007
```

然后更新 API 网关配置中的端口。

### 方法3: 检查 macOS 防火墙

```bash
# 查看防火墙状态
/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate

# 如果启用，可以临时禁用测试
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --setglobalstate off
```

### 方法4: 使用 sudo（不推荐，仅用于测试）

```bash
sudo python3 -m uvicorn main:app --reload --port 8007
```

### 方法5: 检查系统完整性保护（SIP）

如果问题持续，可能是 macOS 的系统完整性保护导致的。通常不需要修改 SIP 设置。

## 推荐方案

最简单的方法是：

1. **检查并清理端口**：
```bash
lsof -i :8007
# 如果有进程，kill 掉
```

2. **直接在前台运行查看详细错误**：
```bash
cd /Users/yue/CursorTest/DataRisk/backend/system-config
python3 -m uvicorn main:app --reload --port 8007
```

这样可以看到完整的错误信息。

3. **如果仍然失败，尝试其他端口**：
```bash
python3 -m uvicorn main:app --reload --port 18007
```

## 相关文档

- [启动服务指南](START_SERVICES.md)
- [系统配置模块](SYSTEM_CONFIG.md)







