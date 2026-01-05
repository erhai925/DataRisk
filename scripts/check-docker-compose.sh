#!/bin/bash
# 检查 Docker Compose 是否安装

echo "检查 Docker Compose 安装状态..."

# 检查 docker compose (新版本，Docker Desktop)
if command -v docker &> /dev/null && docker compose version &> /dev/null; then
    echo "✓ 找到 docker compose (Docker Desktop)"
    docker compose version
    echo ""
    echo "可以使用命令: docker compose"
    exit 0
fi

# 检查 docker-compose (旧版本，独立安装)
if command -v docker-compose &> /dev/null; then
    echo "✓ 找到 docker-compose (独立安装)"
    docker-compose --version
    echo ""
    echo "可以使用命令: docker-compose"
    exit 0
fi

# 都没有找到
echo "✗ 未找到 Docker Compose"
echo ""
echo "请选择以下方式之一安装:"
echo ""
echo "方式1: 安装 Docker Desktop (推荐)"
echo "  下载地址: https://www.docker.com/products/docker-desktop"
echo "  安装后使用: docker compose"
echo ""
echo "方式2: 独立安装 docker-compose"
echo "  Linux:"
echo "    sudo curl -L \"https://github.com/docker/compose/releases/latest/download/docker-compose-\$(uname -s)-\$(uname -m)\" -o /usr/local/bin/docker-compose"
echo "    sudo chmod +x /usr/local/bin/docker-compose"
echo ""
echo "  macOS (使用 Homebrew):"
echo "    brew install docker-compose"
echo ""
echo "  安装后使用: docker-compose"
echo ""
exit 1







