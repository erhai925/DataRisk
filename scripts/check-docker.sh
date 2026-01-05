#!/bin/bash
# 检查 Docker 是否安装

echo "检查 Docker 安装状态..."
echo ""

# 检查 docker 命令
if command -v docker &> /dev/null; then
    echo "✓ 找到 docker 命令"
    docker --version
    echo ""
    
    # 检查 Docker 是否运行
    if docker ps &> /dev/null; then
        echo "✓ Docker 服务正在运行"
    else
        echo "✗ Docker 服务未运行"
        echo ""
        echo "请启动 Docker:"
        echo "  - macOS/Windows: 启动 Docker Desktop 应用"
        echo "  - Linux: sudo systemctl start docker"
    fi
    
    # 检查 docker compose
    if docker compose version &> /dev/null 2>&1; then
        echo "✓ 找到 docker compose (Docker Desktop)"
        docker compose version
        echo ""
        echo "可以使用命令: docker compose"
    elif command -v docker-compose &> /dev/null; then
        echo "✓ 找到 docker-compose (独立安装)"
        docker-compose --version
        echo ""
        echo "可以使用命令: docker-compose"
    else
        echo "✗ 未找到 Docker Compose"
        echo ""
        echo "请安装 Docker Compose:"
        echo "  - Docker Desktop 已包含 docker compose"
        echo "  - 或独立安装: brew install docker-compose (macOS)"
    fi
    
    exit 0
fi

# Docker 未安装
echo "✗ 未找到 Docker"
echo ""
echo "请安装 Docker:"
echo ""
echo "方式1: Docker Desktop (推荐，适用于 macOS/Windows)"
echo "  下载地址: https://www.docker.com/products/docker-desktop"
echo "  安装步骤:"
echo "    1. 下载 Docker Desktop"
echo "    2. 安装并启动 Docker Desktop"
echo "    3. 等待 Docker 启动完成"
echo "    4. 验证: docker --version"
echo ""
echo "方式2: 命令行安装 (Linux)"
echo "  Ubuntu/Debian:"
echo "    curl -fsSL https://get.docker.com -o get-docker.sh"
echo "    sudo sh get-docker.sh"
echo ""
echo "  CentOS/RHEL:"
echo "    sudo yum install -y docker"
echo "    sudo systemctl start docker"
echo "    sudo systemctl enable docker"
echo ""
echo "方式3: 使用包管理器 (macOS)"
echo "  brew install --cask docker"
echo ""
echo "安装完成后，请重新运行此脚本验证安装。"
echo ""
exit 1







