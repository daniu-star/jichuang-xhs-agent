#!/bin/bash
set -e

export PYTHONIOENCODING=utf-8

cd "$(dirname "$0")/.."

if [ -x ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
else
    PYTHON="python3"
    echo "[提示] 未找到 .venv/bin/python，使用系统 Python"
fi

echo "[信息] 诊断使用解释器: $PYTHON"
$PYTHON scripts/doctor.py
