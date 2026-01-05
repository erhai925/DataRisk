#!/bin/bash
# 配置 Homebrew 使用国内镜像

echo "=========================================="
echo "配置 Homebrew 使用国内镜像"
echo "=========================================="
echo ""

# 检查 Homebrew 是否安装
if ! command -v brew &> /dev/null; then
    echo "错误: 未找到 Homebrew，请先安装 Homebrew"
    exit 1
fi

echo "请选择镜像源:"
echo "1. 清华大学镜像 (推荐)"
echo "2. 中科大镜像"
echo "3. 阿里云镜像"
read -p "请输入选项 (1-3): " choice

case $choice in
    1)
        BREW_REPO="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git"
        CORE_REPO="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git"
        BOTTLE_DOMAIN="https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles"
        API_DOMAIN="https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api"
        echo "使用清华大学镜像"
        ;;
    2)
        BREW_REPO="https://mirrors.ustc.edu.cn/brew.git"
        CORE_REPO="https://mirrors.ustc.edu.cn/homebrew-core.git"
        BOTTLE_DOMAIN="https://mirrors.ustc.edu.cn/homebrew-bottles"
        API_DOMAIN="https://mirrors.ustc.edu.cn/homebrew-bottles/api"
        echo "使用中科大镜像"
        ;;
    3)
        BREW_REPO="https://mirrors.aliyun.com/homebrew/brew.git"
        CORE_REPO="https://mirrors.aliyun.com/homebrew/homebrew-core.git"
        BOTTLE_DOMAIN="https://mirrors.aliyun.com/homebrew/homebrew-bottles"
        API_DOMAIN="https://mirrors.aliyun.com/homebrew/homebrew-bottles/api"
        echo "使用阿里云镜像"
        ;;
    *)
        echo "无效选项，使用默认: 清华大学镜像"
        BREW_REPO="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git"
        CORE_REPO="https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git"
        BOTTLE_DOMAIN="https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles"
        API_DOMAIN="https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles/api"
        ;;
esac

echo ""
echo "配置 Homebrew 源..."

# 替换 Homebrew 源
git -C "$(brew --repo)" remote set-url origin "$BREW_REPO"
git -C "$(brew --repo homebrew/core)" remote set-url origin "$CORE_REPO"

echo "✓ Homebrew 源已配置"

# 配置 bottle 镜像
echo ""
echo "配置 bottle 镜像（解决下载失败问题）..."

# 检测使用的 shell
if [ -n "$ZSH_VERSION" ]; then
    SHELL_RC="$HOME/.zshrc"
elif [ -n "$BASH_VERSION" ]; then
    SHELL_RC="$HOME/.bash_profile"
else
    SHELL_RC="$HOME/.zshrc"
fi

# 检查是否已配置
if grep -q "HOMEBREW_BOTTLE_DOMAIN" "$SHELL_RC" 2>/dev/null; then
    echo "检测到已有 bottle 配置，更新中..."
    # 删除旧配置
    sed -i.bak '/HOMEBREW_BOTTLE_DOMAIN/d' "$SHELL_RC"
fi

# 添加新配置
echo "" >> "$SHELL_RC"
echo "# Homebrew 镜像配置" >> "$SHELL_RC"
echo "export HOMEBREW_BOTTLE_DOMAIN=$BOTTLE_DOMAIN" >> "$SHELL_RC"
echo "export HOMEBREW_API_DOMAIN=$API_DOMAIN" >> "$SHELL_RC"

# 同时配置到 bash_profile（如果使用 zsh）
if [ -n "$ZSH_VERSION" ] && [ -f "$HOME/.bash_profile" ]; then
    if grep -q "HOMEBREW_BOTTLE_DOMAIN\|HOMEBREW_API_DOMAIN" "$HOME/.bash_profile" 2>/dev/null; then
        sed -i.bak '/HOMEBREW_BOTTLE_DOMAIN/d; /HOMEBREW_API_DOMAIN/d' "$HOME/.bash_profile"
    fi
    echo "" >> "$HOME/.bash_profile"
    echo "# Homebrew 镜像配置" >> "$HOME/.bash_profile"
    echo "export HOMEBREW_BOTTLE_DOMAIN=$BOTTLE_DOMAIN" >> "$HOME/.bash_profile"
    echo "export HOMEBREW_API_DOMAIN=$API_DOMAIN" >> "$HOME/.bash_profile"
fi

# 立即生效
export HOMEBREW_BOTTLE_DOMAIN="$BOTTLE_DOMAIN"
export HOMEBREW_API_DOMAIN="$API_DOMAIN"

echo "✓ bottle 镜像已配置到 $SHELL_RC"
echo "✓ 当前会话已生效"

echo ""
echo "更新 Homebrew..."
brew update

echo ""
echo "=========================================="
echo "配置完成！"
echo "=========================================="
echo ""
echo "配置信息:"
echo "  Homebrew 源: $BREW_REPO"
echo "  Core 源: $CORE_REPO"
echo "  Bottle 镜像: $BOTTLE_DOMAIN"
echo "  API 镜像: $API_DOMAIN"
echo ""
echo "验证配置:"
echo "  echo \$HOMEBREW_BOTTLE_DOMAIN"
echo "  echo \$HOMEBREW_API_DOMAIN"
echo ""
echo "如果新开终端，请运行:"
echo "  source $SHELL_RC"
echo ""

