"""Wait for the local service to become healthy, then open it in the browser."""

from __future__ import annotations

import argparse
import os
import sys
import time
import urllib.request


def wait_for_health(url: str, timeout: float = 120.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return True
        except Exception:  # broad-except: 边界层，等待服务就绪的轮询边界：连接未通属预期，继续重试
            pass
        time.sleep(0.5)
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--health-url", default="http://127.0.0.1:8765/api/health")
    parser.add_argument("--timeout", type=float, default=120.0)
    args = parser.parse_args(argv)

    if os.environ.get("JICHUANG_NO_BROWSER") == "1":
        return 0
    if not wait_for_health(args.health_url, args.timeout):
        return 1
    os.startfile(args.url)  # type: ignore[attr-defined]
    return 0


if __name__ == "__main__":
    sys.exit(main())
