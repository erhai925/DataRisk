# Python 安装指南

本指南帮助您在不同操作系统上安装 Python 和 pip。

## macOS 安装

### 方式1: 使用 Homebrew (推荐)

```bash
# 安装 Python
brew install python@3.11

# 验证安装
python3 --version
pip3 --version
```

### 方式2: 使用官方安装包

1. 访问: https://www.python.org/downloads/
2. 下载 Python 3.10+ 安装包
3. 运行安装程序
4. 确保勾选 "Add Python to PATH"

### 方式3: 使用 pyenv (管理多个 Python 版本)

```bash
# 安装 pyenv
brew install pyenv

# 安装 Python 3.11
pyenv install 3.11.0

# 设置为全局版本
pyenv global 3.11.0

# 添加到 PATH
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo 'export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init -)"' >> ~/.zshrc
source ~/.zshrc
```

## Linux 安装

### Ubuntu/Debian

```bash
# 安装 Python 3 和 pip
sudo apt-get update
sudo apt-get install python3 python3-pip python3-venv

# 验证安装
python3 --version
pip3 --version
```

### CentOS/RHEL

```bash
# 安装 Python 3 和 pip
sudo yum install python3 python3-pip

# 或使用 dnf (较新版本)
sudo dnf install python3 python3-pip

# 验证安装
python3 --version
pip3 --version
```

## 安装 pip (如果 Python 已安装但没有 pip)

### macOS/Linux

```bash
# 方法1: 使用 ensurepip
python3 -m ensurepip --upgrade

# 方法2: 使用 get-pip.py
curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
python3 get-pip.py
rm get-pip.py

# 验证
pip3 --version
# 或
python3 -m pip --version
```

## 使用虚拟环境 (推荐)

### 创建虚拟环境

```bash
# 在项目根目录
cd /Users/yue/CursorTest/DataRisk

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate

# Windows:
# venv\Scripts\activate
```

### 在虚拟环境中安装依赖

```bash
# 激活虚拟环境后
cd shared
pip install -r requirements.txt
```

### 退出虚拟环境

```bash
deactivate
```

## 验证安装

```bash
# 检查 Python 版本 (应该是 3.10+)
python3 --version

# 检查 pip 版本
pip3 --version
# 或
python3 -m pip --version
```

## 常见问题

### 问题: pip: command not found

**解决方案**:

1. **使用 pip3**:
   ```bash
   pip3 install -r requirements.txt
   ```

2. **使用 python3 -m pip**:
   ```bash
   python3 -m pip install -r requirements.txt
   ```

3. **安装 pip**:
   ```bash
   python3 -m ensurepip --upgrade
   ```

### 问题: Python 版本过低

**检查版本**:
```bash
python3 --version
```

**需要 Python 3.10+**，如果版本过低：

```bash
# macOS (使用 Homebrew)
brew install python@3.11

# Linux (Ubuntu/Debian)
sudo apt-get install python3.11 python3.11-pip

# 然后使用 python3.11
python3.11 -m pip install -r requirements.txt
```

### 问题: 权限错误

如果遇到权限错误，使用 `--user` 标志：

```bash
pip3 install --user -r requirements.txt
```

或使用虚拟环境（推荐）。

### 问题: 网络问题导致 pip 安装失败

**使用国内镜像**:

```bash
# 使用清华大学镜像
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或永久配置
pip3 config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

**其他镜像**:
- 中科大: https://pypi.mirrors.ustc.edu.cn/simple
- 阿里云: https://mirrors.aliyun.com/pypi/simple
- 豆瓣: https://pypi.douban.com/simple

## 项目安装步骤

```bash
# 1. 确保 Python 3.10+ 已安装
python3 --version

# 2. 创建虚拟环境 (推荐)
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
cd shared
pip install -r requirements.txt

# 或使用 pip3
pip3 install -r requirements.txt

# 或使用 python3 -m pip
python3 -m pip install -r requirements.txt
```

## 下一步

安装完 Python 依赖后，继续：
1. 安装前端依赖: `cd frontend && npm install`
2. 启动开发环境: `make dev-local`







