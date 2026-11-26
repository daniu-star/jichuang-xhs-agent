"""运营界面关键链路浏览器回归脚本（人工验收 / CI 直接运行）。

用法（项目根目录）：

    python scripts/ui_paths.py                # 无头模式，输出 JSON 报告
    python scripts/ui_paths.py --headed       # 有头模式，便于人工观察
    python scripts/ui_paths.py --only h,a     # 只跑指定链路（a—h）

报告字段：paths（逐条状态/耗时/截图）、failures（失败明细）、passed/failed、
screenshots（截图目录）、server（本次使用的临时端口）。有失败时退出码 1。

与 pytest 版本（tests/ui/test_ops_paths.py）共用 tests/ui/paths.py 的同一份实现，
区别只是本脚本在进程内拉起临时数据目录与独立端口的服务，不依赖 pytest。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="运营界面关键链路浏览器回归")
    parser.add_argument("--headed", action="store_true", help="有头模式运行（默认无头）")
    parser.add_argument("--only", default="", help="只跑指定链路，逗号分隔，例如 h,a")
    args = parser.parse_args()

    # 必须在导入 app.* 之前设置：配置在导入时固化，晚改环境变量不会生效
    data_dir = tempfile.mkdtemp(prefix="jichuang-ui-paths-")
    os.environ["JICHUANG_DATA_DIR"] = data_dir
    os.environ["ENABLE_SCHEDULER"] = "false"

    from tests.ui import harness, paths

    only = {item.strip() for item in args.only.split(",") if item.strip()}
    cases = [case for case in paths.KEY_PATHS if not only or case[0] in only]
    report = {
        "paths": [],
        "failures": [],
        "passed": 0,
        "failed": 0,
        "screenshots": str(harness.SCREENSHOT_ROOT),
        "data_dir": data_dir,
        "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    started = time.time()
    try:
        with harness.running_server() as server, harness.open_page(headless=not args.headed) as page:
            report["server"] = server.base_url
            trace = harness.ApiTrace()
            trace.attach(page)
            for key, name, case in cases:
                entry = {"key": key, "name": name}
                begin = time.time()
                try:
                    problems = list(case(page, trace, server.base_url))
                except Exception as error:  # noqa: BLE001 - 单条失败不终止其余链路  # broad-except: 边界层，UI 巡检边界：单条链路失败写进报告并继续跑其余链路
                    problems = [f"{type(error).__name__}: {error}"]
                    entry["traceback"] = traceback.format_exc(limit=6)
                if trace.errors:
                    problems.append("页面出现未捕获异常：" + "；".join(trace.errors))
                entry["duration_ms"] = int((time.time() - begin) * 1000)
                entry["screenshot"] = paths.save_screenshot(page, f"path-{key}")
                if problems:
                    entry["status"] = "failed"
                    entry["problems"] = problems
                    report["failures"].append({"key": key, "name": name, "problems": problems})
                else:
                    entry["status"] = "passed"
                report["paths"].append(entry)
    except Exception as error:  # noqa: BLE001 - 启动或收尾失败同样进报告  # broad-except: 边界层，UI 巡检边界：服务/浏览器启动失败写进报告
        report["failures"].append(
            {
                "key": "setup",
                "name": "服务/浏览器启动与收尾",
                "problems": [f"{type(error).__name__}: {error}"],
            }
        )
    finally:
        shutil.rmtree(data_dir, ignore_errors=True)

    report["passed"] = sum(1 for item in report["paths"] if item["status"] == "passed")
    report["failed"] = sum(1 for item in report["paths"] if item["status"] == "failed")
    report["duration_ms"] = int((time.time() - started) * 1000)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
