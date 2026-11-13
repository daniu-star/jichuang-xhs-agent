"""运营界面关键链路的浏览器回归测试（tests/ui）。

- `test_ops_paths.py`：pytest 用例，一条链路一条用例，可单独运行；
- `paths.py`：链路实现与断言，`scripts/ui_paths.py` 复用同一份实现产出 JSON 报告；
- `harness.py`：临时服务、Chromium 与真实 API 请求记录。
"""
