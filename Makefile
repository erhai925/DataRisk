.PHONY: help install dev dev-local build test clean setup-local check-services start-postgresql migrate init-postgresql fix-postgresql init-db-user init-test-data init-full-test-data start-system-config check-system-config test-captcha start-services start-all-backend restart-risk-analysis restart-risk-assessment restart-report restart-api-gateway check-test-data

help:
	@echo "可用命令:"
	@echo "  make install        - 安装依赖"
	@echo "  make setup-local    - 设置本地环境（数据库初始化）"
	@echo "  make check-services - 检查本地服务状态"
	@echo "  make start-postgresql - 启动 PostgreSQL 服务"
	@echo "  make init-postgresql - 初始化并启动 PostgreSQL"
	@echo "  make fix-postgresql - 修复 PostgreSQL Bootstrap 失败问题"
	@echo "  make init-db-user   - 创建数据库用户和数据库"
	@echo "  make init-test-data - 初始化基础测试数据（用户、组织）"
	@echo "  make init-full-test-data - 初始化完整测试数据（评估、风险、资产、报告等）"
	@echo "  make start-system-config - 启动 system-config 服务"
	@echo "  make check-system-config - 检查 system-config 服务状态"
	@echo "  make test-captcha   - 测试验证码功能"
	@echo "  make start-services - 启动 API 网关和 system-config 服务"
	@echo "  make start-all-backend - 启动所有后端服务（8000-8007）"
	@echo "  make restart-risk-analysis - 重启风险分析服务（端口8004）"
	@echo "  make restart-risk-assessment - 重启风险评估服务（端口8002）"
	@echo "  make restart-report - 重启报告服务（端口8006）"
	@echo "  make restart-api-gateway - 重启 API Gateway 服务（端口8000）"
	@echo "  make check-test-data - 检查测试数据是否存在"
	@echo "  make dev-local      - 启动本地开发环境（推荐，自动启动服务）"
	@echo "  make dev            - 启动开发环境（使用Docker）"
	@echo "  make build          - 构建项目"
	@echo "  make test           - 运行测试"
	@echo "  make clean          - 清理临时文件"
	@echo "  make migrate        - 运行数据库迁移"

PROJECT_ROOT := /Users/yue/CursorTest/DataRisk

# 本地环境设置
setup-local:
	@echo "设置本地环境..."
	@$(PROJECT_ROOT)/scripts/setup-local.sh

# 检查本地服务状态
check-services:
	@echo "检查本地服务状态..."
	@bash $(PROJECT_ROOT)/scripts/check-services-status.sh

# 启动 PostgreSQL
start-postgresql:
	@echo "启动 PostgreSQL..."
	@$(PROJECT_ROOT)/scripts/start-postgresql.sh

# 初始化 PostgreSQL
init-postgresql:
	@echo "初始化并启动 PostgreSQL..."
	@$(PROJECT_ROOT)/scripts/init-postgresql.sh

# 修复 PostgreSQL Bootstrap 失败
fix-postgresql:
	@echo "修复 PostgreSQL Bootstrap 失败问题..."
	@$(PROJECT_ROOT)/scripts/fix-postgresql-bootstrap.sh

# 创建数据库用户和数据库
init-db-user:
	@echo "创建数据库用户和数据库..."
	@$(PROJECT_ROOT)/scripts/init-db-user.sh

# 初始化测试数据（基础：用户、组织）
init-test-data:
	@echo "初始化基础测试数据（用户、组织）..."
	@echo "注意: 如果遇到数据库错误，请先运行 'make init-db-user'"
	@cd $(PROJECT_ROOT) && python3 scripts/init_test_data.py

# 初始化完整测试数据（评估、风险、资产、报告等）
init-full-test-data:
	@echo "初始化完整测试数据（评估、风险、资产、报告等）..."
	@echo "注意: 请先运行 'make init-test-data' 创建基础数据"
	@cd $(PROJECT_ROOT) && python3 scripts/init_full_test_data.py

# 启动 system-config 服务
start-system-config:
	@echo "启动 system-config 服务..."
	@$(PROJECT_ROOT)/scripts/start-system-config.sh

# 检查 system-config 服务状态
check-system-config:
	@echo "检查 system-config 服务状态..."
	@$(PROJECT_ROOT)/scripts/check-system-config.sh

# 测试验证码功能
test-captcha:
	@echo "测试验证码功能..."
	@$(PROJECT_ROOT)/scripts/test-captcha.sh

# 启动 API 网关和 system-config 服务
start-services:
	@echo "启动必需服务..."
	@$(PROJECT_ROOT)/scripts/start-all-services.sh

# 启动所有后端服务
start-all-backend:
	@echo "启动所有后端服务..."
	@bash $(PROJECT_ROOT)/scripts/start-all-backend-services.sh

restart-risk-analysis:
	@echo "重启风险分析服务..."
	@$(PROJECT_ROOT)/scripts/restart-risk-analysis.sh

restart-risk-assessment:
	@echo "重启风险评估服务..."
	@$(PROJECT_ROOT)/scripts/restart-risk-assessment.sh

restart-report:
	@echo "重启报告服务..."
	@bash $(PROJECT_ROOT)/scripts/restart-report.sh

restart-api-gateway:
	@echo "重启 API Gateway 服务..."
	@bash $(PROJECT_ROOT)/scripts/restart-api-gateway.sh

check-test-data:
	@echo "检查测试数据..."
	@cd $(PROJECT_ROOT) && python3 scripts/check-test-data.py

install:
	@echo "检查 Python 和 pip..."
	@if command -v python3 &> /dev/null; then \
		if command -v pip3 &> /dev/null; then \
			PIP_CMD="pip3"; \
		elif python3 -m pip --version &> /dev/null 2>&1; then \
			PIP_CMD="python3 -m pip"; \
		else \
			echo "错误: 未找到 pip，请先安装 pip"; \
			echo "运行: python3 -m ensurepip --upgrade"; \
			exit 1; \
		fi; \
		echo "使用命令: $$PIP_CMD"; \
		echo "安装后端依赖..."; \
		cd $(PROJECT_ROOT)/shared && $$PIP_CMD install -r requirements.txt; \
	else \
		echo "错误: 未找到 Python3，请先安装 Python 3.10+"; \
		echo "macOS: brew install python@3.11"; \
		echo "Linux: sudo apt-get install python3 python3-pip"; \
		exit 1; \
	fi
	@echo "安装前端依赖..."
	cd $(PROJECT_ROOT)/frontend && npm install

# 本地开发环境（推荐，不需要Docker）
dev-local:
	@echo "启动本地开发环境..."
	@echo "检查并启动必需服务..."
	@$(PROJECT_ROOT)/scripts/start-services-local.sh || exit 1
	@echo ""
	@echo "启动后端服务..."
	@cd $(PROJECT_ROOT)/backend/api-gateway && uvicorn main:app --reload --port 8000 > /dev/null 2>&1 &
	@cd $(PROJECT_ROOT)/backend/assessment-prep && uvicorn main:app --reload --port 8001 > /dev/null 2>&1 &
	@cd $(PROJECT_ROOT)/backend/risk-assessment && uvicorn main:app --reload --port 8002 > /dev/null 2>&1 &
	@cd $(PROJECT_ROOT)/backend/tech-detection && uvicorn main:app --reload --port 8003 > /dev/null 2>&1 &
	@cd $(PROJECT_ROOT)/backend/risk-analysis && uvicorn main:app --reload --port 8004 > /dev/null 2>&1 &
	@cd $(PROJECT_ROOT)/backend/risk-disposal && uvicorn main:app --reload --port 8005 > /dev/null 2>&1 &
	@cd $(PROJECT_ROOT)/backend/report && uvicorn main:app --reload --port 8006 > /dev/null 2>&1 &
	@cd $(PROJECT_ROOT)/backend/system-config && uvicorn main:app --reload --port 8007 > /dev/null 2>&1 &
	@echo "等待后端服务启动..."
	@sleep 3
	@echo "启动前端服务..."
	@cd $(PROJECT_ROOT)/frontend && npm run dev

# Docker开发环境（可选）
dev:
	@echo "启动Docker开发环境..."
	@if command -v docker > /dev/null 2>&1; then \
		if docker compose version > /dev/null 2>&1; then \
			cd $(PROJECT_ROOT) && docker compose up -d; \
		elif command -v docker-compose > /dev/null 2>&1; then \
			cd $(PROJECT_ROOT) && docker-compose up -d; \
		else \
			echo "错误: 未找到 Docker Compose"; \
			exit 1; \
		fi; \
		@echo "等待服务启动..."; \
		sleep 5; \
		@echo "启动后端服务..."; \
		cd $(PROJECT_ROOT)/backend/api-gateway && uvicorn main:app --reload --port 8000 & \
		cd $(PROJECT_ROOT)/backend/assessment-prep && uvicorn main:app --reload --port 8001 & \
		cd $(PROJECT_ROOT)/backend/risk-assessment && uvicorn main:app --reload --port 8002 & \
		cd $(PROJECT_ROOT)/backend/tech-detection && uvicorn main:app --reload --port 8003 & \
		cd $(PROJECT_ROOT)/backend/risk-analysis && uvicorn main:app --reload --port 8004 & \
		cd $(PROJECT_ROOT)/backend/risk-disposal && uvicorn main:app --reload --port 8005 & \
		cd $(PROJECT_ROOT)/backend/report && uvicorn main:app --reload --port 8006 & \
		@echo "启动前端服务..."; \
		cd $(PROJECT_ROOT)/frontend && npm run dev; \
	else \
		echo "错误: 未找到 Docker，请使用 'make dev-local' 启动本地模式"; \
		exit 1; \
	fi

build:
	@echo "构建前端..."
	cd $(PROJECT_ROOT)/frontend && npm run build

test:
	@echo "运行测试..."
	cd $(PROJECT_ROOT) && pytest backend/**/tests/

clean:
	@echo "清理临时文件..."
	cd $(PROJECT_ROOT) && find . -type d -name __pycache__ -exec rm -r {} +
	cd $(PROJECT_ROOT) && find . -type f -name "*.pyc" -delete
	cd $(PROJECT_ROOT) && find . -type d -name ".pytest_cache" -exec rm -r {} +
	rm -rf $(PROJECT_ROOT)/frontend/dist
	rm -rf $(PROJECT_ROOT)/frontend/node_modules/.vite

docker-up:
	@echo "检查 Docker 安装..."
	@if ! command -v docker > /dev/null 2>&1; then \
		echo "错误: 未找到 Docker，请先安装 Docker"; \
		echo "运行 'make check-docker' 查看安装说明"; \
		exit 1; \
	fi
	@echo "启动Docker服务..."
	@echo "使用命令: $(DOCKER_COMPOSE)"
	cd $(PROJECT_ROOT) && $(DOCKER_COMPOSE) up -d

docker-down:
	@echo "停止Docker服务..."
	@echo "使用命令: $(DOCKER_COMPOSE)"
	cd $(PROJECT_ROOT) && $(DOCKER_COMPOSE) down

migrate:
	@echo "运行数据库迁移..."
	cd $(PROJECT_ROOT)/backend/api-gateway && alembic upgrade head

