# 安装 Uvicorn

## 问题：uvicorn: command not found

如果遇到这个错误，说明 uvicorn 没有安装或不在 PATH 中。

## 解决方案

### 方法1: 安装项目依赖（推荐）

```bash
# 安装共享依赖（包含 uvicorn）
cd /Users/yue/CursorTest/DataRisk/shared
pip3 install -r requirements.txt

# 或安装 system-config 服务的依赖
cd /Users/yue/CursorTest/DataRisk/backend/system-config
pip3 install -r requirements.txt
```

### 方法2: 直接安装 uvicorn

```bash
pip3 install uvicorn[standard]
```

### 方法3: 使用 Python 模块方式运行

如果 uvicorn 已安装但不在 PATH 中，可以使用：

```bash
cd backend/system-config
python3 -m uvicorn main:app --reload --port 8007
```

## 验证安装

```bash
# 检查 uvicorn 是否安装
uvicorn --version

# 或
python3 -m uvicorn --version
```

## 使用虚拟环境（推荐）

为了避免依赖冲突，建议使用虚拟环境：

```bash
# 创建虚拟环境
cd /Users/yue/CursorTest/DataRisk
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
cd shared
pip install -r requirements.txt

# 启动服务
cd ../backend/system-config
uvicorn main:app --reload --port 8007
```

## 相关文档

- [操作手册](OPERATION_MANUAL.md)
- [启动服务指南](START_SERVICES.md)







