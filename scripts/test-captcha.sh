#!/bin/bash
# 测试验证码功能

echo "=========================================="
echo "测试验证码功能"
echo "=========================================="
echo ""

# 检查 system-config 服务
echo "1. 检查 system-config 服务（端口 8007）..."
if curl -s http://localhost:8007/health > /dev/null 2>&1; then
    echo "✓ system-config 服务运行中"
    curl -s http://localhost:8007/health
    echo ""
else
    echo "✗ system-config 服务未运行"
    echo "  启动命令: cd backend/system-config && python3 -m uvicorn main:app --reload --port 8007"
    echo ""
fi

# 检查 API 网关
echo "2. 检查 API 网关（端口 8000）..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✓ API 网关运行中"
    curl -s http://localhost:8000/health
    echo ""
else
    echo "✗ API 网关未运行"
    echo "  启动命令: cd backend/api-gateway && python3 -m uvicorn main:app --reload --port 8000"
    echo ""
fi

# 测试验证码接口（直接访问 system-config）
echo "3. 测试 system-config 验证码接口..."
CAPTCHA_RESPONSE=$(curl -s -I http://localhost:8007/api/auth/captcha)
if echo "$CAPTCHA_RESPONSE" | grep -q "200\|image"; then
    echo "✓ system-config 验证码接口正常"
    CAPTCHA_ID=$(echo "$CAPTCHA_RESPONSE" | grep -i "x-captcha-id" | cut -d' ' -f2 | tr -d '\r')
    echo "  验证码ID: $CAPTCHA_ID"
    echo "  下载验证码图片: curl http://localhost:8007/api/auth/captcha -o /tmp/captcha.png"
    curl -s http://localhost:8007/api/auth/captcha -o /tmp/captcha.png
    if [ -f /tmp/captcha.png ] && [ -s /tmp/captcha.png ]; then
        echo "  ✓ 验证码图片下载成功（大小: $(stat -f%z /tmp/captcha.png 2>/dev/null || stat -c%s /tmp/captcha.png 2>/dev/null) 字节）"
    else
        echo "  ✗ 验证码图片下载失败"
    fi
else
    echo "✗ system-config 验证码接口失败"
    echo "$CAPTCHA_RESPONSE"
fi
echo ""

# 测试验证码接口（通过 API 网关）
echo "4. 测试 API 网关验证码接口..."
GATEWAY_RESPONSE=$(curl -s -I http://localhost:8000/api/auth/captcha)
if echo "$GATEWAY_RESPONSE" | grep -q "200\|image"; then
    echo "✓ API 网关验证码接口正常"
    GATEWAY_CAPTCHA_ID=$(echo "$GATEWAY_RESPONSE" | grep -i "x-captcha-id" | cut -d' ' -f2 | tr -d '\r')
    echo "  验证码ID: $GATEWAY_CAPTCHA_ID"
    echo "  下载验证码图片: curl http://localhost:8000/api/auth/captcha -o /tmp/captcha-gateway.png"
    curl -s http://localhost:8000/api/auth/captcha -o /tmp/captcha-gateway.png
    if [ -f /tmp/captcha-gateway.png ] && [ -s /tmp/captcha-gateway.png ]; then
        echo "  ✓ 验证码图片下载成功（大小: $(stat -f%z /tmp/captcha-gateway.png 2>/dev/null || stat -c%s /tmp/captcha-gateway.png 2>/dev/null) 字节）"
    else
        echo "  ✗ 验证码图片下载失败"
    fi
else
    echo "✗ API 网关验证码接口失败"
    echo "$GATEWAY_RESPONSE"
fi
echo ""

# 检查 Pillow
echo "5. 检查 Pillow 依赖..."
if python3 -c "import PIL; print('Pillow已安装')" 2>/dev/null; then
    echo "✓ Pillow 已安装"
else
    echo "✗ Pillow 未安装"
    echo "  安装命令: pip3 install Pillow"
fi
echo ""

echo "=========================================="
echo "测试完成"
echo "=========================================="
echo ""
echo "如果验证码仍然失败，请："
echo "1. 检查浏览器控制台（F12）查看错误"
echo "2. 检查网络请求（Network 标签）"
echo "3. 查看服务日志"







