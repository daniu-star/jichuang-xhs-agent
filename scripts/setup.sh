#!/bin/bash
set -e

# 切换到项目根目录
cd "$(dirname "$0")/.."

echo "开始安装即创项目依赖..."

# 创建虚拟环境（如果不存在）
if [ ! -d ".venv" ]; then
    echo "创建Python虚拟环境..."
    python3 -m venv .venv
fi

# 安装Python依赖
echo "安装Python依赖包..."
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -r vendor/Spider_XHS/requirements.txt

# 安装Playwright浏览器
echo "安装Playwright浏览器..."
.venv/bin/playwright install chromium

# 安装Spider_XHS的npm依赖
if [ -f "vendor/Spider_XHS/package.json" ]; then
    echo "安装Spider_XHS的npm依赖..."
    cd vendor/Spider_XHS
    npm install
    cd ../..
fi

# 复制环境变量配置（如果不存在）
if [ ! -f ".env" ]; then
    echo "创建环境变量配置文件..."
    cp .env.example .env
fi

echo ""
echo "安装完成，正在执行运行前诊断..."
.venv/bin/python scripts/doctor.py || true

echo ""
echo "✅ 安装完成！"
echo "请按需编辑 .env 文件配置环境变量"
echo "然后运行 scripts/start.sh 启动服务"