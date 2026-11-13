# Cookie 填写模板（照做即可）

> `.env` 里的 `XHS_COOKIE_FILE` 已经指向项目根目录的 **`cookie .md`**，
> 你只需要把下面第 1 步复制的整行 Cookie **粘贴进 `cookie .md`**（全选删除后粘贴，保存）。
> 不需要改 `.env`，也不要把 Cookie 写进本文件。

## 1. 复制整行 Cookie

**采集（只读）需要的登录：**

1. 用 Chrome 打开 <https://www.xiaohongshu.com> 并确认已登录；
2. 按 `F12` → 切到 **Network** 面板 → 刷新页面 → 点任意一个 `xiaohongshu.com` 的请求；
3. 在 **Request Headers** 里找到 `Cookie:`，复制**冒号后面的整行**（很长，含 `a1=...; web_session=...; ...`）。

**真实发布额外需要 Creator 登录：**

4. 新标签页打开 <https://creator.xiaohongshu.com> 登录一次（同一个 Chrome）；
5. 回到 <https://www.xiaohongshu.com> 按第 2—3 步重新复制。这样整行里会包含
   `access-token-creator.xiaohongshu.com=...`（没有它，发布前检查一定会拦住）。

## 2. 粘贴到 `cookie .md`

- 用记事本 / VS Code 打开项目根目录的 `cookie .md`；
- **全选删除**（里面是旧 Cookie，重新导出后必须整行覆盖，不能拼接）；
- 粘贴第 1 步复制的整行，保存。**一行到底，不要换行、不要加引号、不要加 `Cookie:` 前缀**
  （脚本会自动去掉 `Cookie:` 前缀和代码块标记）。

## 3. 粘贴后自查（不会打印 Cookie 值，只显示字段名）

```bat
scripts\py.cmd scripts\verify_real_ready.py
```

看到下面三行都 ✅ 才算填对：

```
[✅] Cookie 已读取：N 个字段（来源 XHS_COOKIE_FILE）
[✅] 采集必需字段：a1、web_session
[✅] 发布必需字段：access-token-creator.xiaohongshu.com
```

再加 `--online` 会真实请求一次 `user/me` 验证登录态（会联网，约 3—10 秒）：

```bat
scripts\py.cmd scripts\verify_real_ready.py --online
```

## 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `[❌] Cookie 未配置` | `cookie .md` 不存在、为空，或仍是从 macOS 拷来的旧路径 | 按第 1—2 步粘贴；确认 `.env` 的 `XHS_COOKIE_FILE` 指向本机 `cookie .md` |
| 在线检查返回“登录已过期” | Cookie 过期 / 复制的是未登录页面的 Cookie | 重新登录后按第 1 步重新复制 |
| `[❌] 缺 access-token-creator.xiaohongshu.com` | 只登录了网页端，没登录 Creator 中心 | 按第 4 步登录 creator.xiaohongshu.com 后再复制整行 |
| `[❌] 缺依赖 curl_cffi/execjs/...` | 用系统 Python 运行了命令 | 用 `scripts\py.cmd`（自动选 `.venv-win`），或执行 `scripts\setup_windows.ps1` |

> 安全提醒：`cookie .md` 和 `.env` 都已在 `.gitignore` 里，不会被提交；不要把它们发到群里或贴进 issue。
