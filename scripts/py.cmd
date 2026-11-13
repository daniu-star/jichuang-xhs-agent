@echo off
setlocal
rem 统一解释器入口：优先 .venv-win（Spider 依赖装在这里），其次 .venv，最后系统 Python。
rem 用法：scripts\py.cmd scripts\doctor.py --json
set "ROOT=%~dp0.."

if exist "%ROOT%\.venv-win\Scripts\python.exe" goto use_venv_win
if exist "%ROOT%\.venv\Scripts\python.exe" goto use_venv
goto use_system

:use_venv_win
"%ROOT%\.venv-win\Scripts\python.exe" %*
exit /b %ERRORLEVEL%

:use_venv
"%ROOT%\.venv\Scripts\python.exe" %*
exit /b %ERRORLEVEL%

:use_system
where python >nul 2>nul
if errorlevel 1 goto no_python
echo [提示] 未找到 .venv-win / .venv，回退系统 Python；Spider 依赖可能缺失。 1>&2
python %*
exit /b %ERRORLEVEL%

:no_python
echo [错误] 未找到 Python。请先执行 scripts\setup_windows.ps1，或安装 Python 3.11+ 后重试。 1>&2
exit /b 2
