#!/bin/bash
set -e

export PYTHONIOENCODING=utf-8

echo ""
echo "  ╔══════════════════════════════════════════════╗"
echo "  ║   即创 JICREATE · 个人小红书运营 Agent       ║"
echo "  ║   启动中...                                  ║"
echo "  ╚══════════════════════════════════════════════╝"
echo ""

# 切换到项目根目录
cd "$(dirname "$0")/.."

# 确定Python解释器（.venv/Scripts 是 Windows 布局，类 Unix 下不可用）
if [ -x ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
    echo "[OK] 已找到虚拟环境: .venv/bin/python"
else
    PYTHON="python3"
    echo "[INFO] 未找到 .venv/bin/python，将使用系统 Python"
    if [ -d ".venv/Scripts" ]; then
        echo "[警告] 检测到 .venv/Scripts：Windows 布局，当前系统无法执行"
        echo "       如需独立环境，请删除 .venv 后重新执行 scripts/setup.sh"
    fi
    echo "       建议创建虚拟环境："
    echo "       python3 -m venv .venv"
    echo "       source .venv/bin/activate"
    echo "       pip install -r requirements.txt"
    echo ""
fi

# 输出实际使用的解释器
echo "[检查] 解释器版本..."
$PYTHON -c "import sys; print('        Python', sys.version.split()[0], sys.executable)"

# 检查核心依赖
echo "[检查] 验证核心依赖..."
if ! $PYTHON -c "import uvicorn" 2>/dev/null; then
    echo "[安装] 首次运行，正在安装依赖..."
    $PYTHON -m pip install -r requirements.txt --quiet
fi

# 检查Playwright浏览器
if ! $PYTHON -c "from playwright._impl._driver import compute_driver_executable; compute_driver_executable()" 2>/dev/null; then
    echo "[安装] 首次运行，正在安装Playwright浏览器..."
    $PYTHON -m playwright install chromium
fi

# 启动前检查（解释器版本 + 知识库路径；不自动重建知识库）
if ! $PYTHON scripts/preflight.py; then
    echo ""
    echo "[错误] 启动前检查未通过，服务未启动"
    echo "       运行 scripts/doctor.sh 可查看完整诊断"
    exit 1
fi

# 启动服务
echo ""
echo "  ──────────────────────────────────────────────"
echo "   服务地址: http://127.0.0.1:8765"
echo "   按 Ctrl+C 停止服务"
echo "  ──────────────────────────────────────────────"
echo ""

$PYTHON -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload
