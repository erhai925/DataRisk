#!/bin/bash
# 检查所有服务状态

echo "=========================================="
echo "检查服务状态"
echo "=========================================="
echo ""

services=(
  "8000:API Gateway:http://localhost:8000/health"
  "8001:Assessment Prep:http://localhost:8001/assessments"
  "8002:Risk Assessment:http://localhost:8002/health"
  "8003:Tech Detection:http://localhost:8003/health"
  "8004:Risk Analysis:http://localhost:8004/health"
  "8005:Risk Disposal:http://localhost:8005/health"
  "8006:Report:http://localhost:8006/health"
  "8007:System Config:http://localhost:8007/health"
)

all_running=true

for service in "${services[@]}"; do
  port="${service%%:*}"
  rest="${service#*:}"
  name="${rest%%:*}"
  url="${rest#*:}"
  
  # 检查端口是否被占用
  if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
    # 检查服务是否响应
    if curl -s "$url" > /dev/null 2>&1; then
      echo "✓ $name (端口 $port) - 运行中且响应正常"
    else
      echo "⚠ $name (端口 $port) - 运行中但无响应"
      all_running=false
    fi
  else
    echo "✗ $name (端口 $port) - 未运行"
    all_running=false
  fi
done

echo ""

if [ "$all_running" = true ]; then
  echo "✓ 所有服务运行正常"
  exit 0
else
  echo "✗ 部分服务未运行或无法响应"
  echo ""
  echo "启动服务:"
  echo "  make start-services"
  echo "  或"
  echo "  make dev-local"
  exit 1
fi







