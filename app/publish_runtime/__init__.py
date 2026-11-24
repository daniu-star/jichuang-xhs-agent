"""发布 Worker 运行时包（R8 从 app.publish_worker 拆分）。

对外兼容入口仍是 app.publish_worker（shim），本包内部按职责分模块：
common / launch / processes / dom / creator / flow / entry。
"""
