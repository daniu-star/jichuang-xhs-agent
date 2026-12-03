$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot
. (Join-Path $PSScriptRoot "_python.ps1")

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
# 默认安全：与 .env.example 一致（不自动发布、灰度只读）。需要发布时显式改这里或 .env。
$env:ENABLE_XHS_PUBLISH = "false"
$env:XHS_GRAY_MODE = "readonly"

function Get-PortOwnerPids {
    param([int]$Port)
    $result = @()
    try {
        $result = @(Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue |
            Select-Object -ExpandProperty OwningProcess -Unique)
    } catch {
    }
    if (-not $result) {
        try {
            $result = @(netstat -ano | Select-String -Pattern ":$Port\s+.*LISTENING" |
                ForEach-Object { if ($_.Line -match "\s+(\d+)\s*$") { [int]$Matches[1] } } |
                Select-Object -Unique)
        } catch {
        }
    }
    return @($result | Where-Object { $_ -and $_ -ne 0 })
}

$owners = @(Get-PortOwnerPids -Port 8765 | Select-Object -Unique)
foreach ($ownerPid in $owners) {
    $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$ownerPid" -ErrorAction SilentlyContinue
    $cmdline = if ($proc) { [string]$proc.CommandLine } else { "" }
    $exePath = if ($proc) { [string]$proc.ExecutablePath } else { "" }
    $procName = if ($proc) { [string]$proc.Name } else { "unknown" }
    $isProjectPath = $cmdline.Contains($projectRoot) -or $exePath.StartsWith($projectRoot, [System.StringComparison]::OrdinalIgnoreCase)
    # venv 的 python.exe 在 Windows 上可能把子进程显示为基础解释器，路径不再包含项目目录；
    # 因此再用命令行里的 uvicorn / app.main 识别本项目服务。
    $isApp = $cmdline -match '(?i)uvicorn' -or $cmdline -match '(?i)app\.main' -or $cmdline -match '(?i)jichuang'
    if (-not ($isProjectPath -or $isApp)) {
        throw "端口 8765 被其他程序占用（PID $ownerPid，$procName）。请先关闭它，再双击 start.bat。"
    }
    Write-Host "[提示] 检测到本项目的旧服务（PID $ownerPid），正在关闭并重启..." -ForegroundColor Yellow
    Stop-Process -Id $ownerPid -Force -ErrorAction SilentlyContinue
}
if ($owners.Count -gt 0) {
    for ($i = 0; $i -lt 20; $i++) {
        if (-not (Get-PortOwnerPids -Port 8765)) { break }
        Start-Sleep -Milliseconds 250
    }
    if (Get-PortOwnerPids -Port 8765) {
        throw "旧服务已关闭，但端口 8765 仍被占用。请稍后重试，或重启电脑。"
    }
}

$python = Resolve-ProjectPython -ProjectRoot $projectRoot
if ($python.Hint) {
    Write-Host "[提示] $($python.Hint)" -ForegroundColor Yellow
}
Write-Host "[信息] 使用解释器：$($python.Path)（$($python.Source)）" -ForegroundColor Cyan

# R13（评测组 H 项）：以前这里没带 --block-on-fail，preflight 默认只报告，
# 于是"启动前检查"实际不拦任何问题（有阻塞项也照样启动）。现在带上门禁：
# 存在阻塞项时 preflight 退出码 2，启动中止。
& $python.Path "scripts\preflight.py" --block-on-fail
if ($LASTEXITCODE -ne 0) {
    Write-Host "[错误] 启动前检查未通过，服务未启动。" -ForegroundColor Red
    Write-Host "       详情：`"$($python.Path)`" scripts\preflight.py --block-on-fail" -ForegroundColor Red
    Write-Host "       表结构落后：`"$($python.Path)`" scripts\migrate_db.py" -ForegroundColor Red
    Write-Host "       其它原因：scripts\doctor.ps1" -ForegroundColor Red
    exit $LASTEXITCODE
}

$url = "http://127.0.0.1:8765/?v=20261106-v5"
if ($env:JICHUANG_NO_BROWSER -ne "1") {
    $opener = Join-Path $PSScriptRoot "open_when_ready.py"
    Start-Process -FilePath $python.Path -ArgumentList @($opener, "--url", $url) -WindowStyle Hidden
}

$reloadArgs = @()
if ($env:JICHUANG_RELOAD -eq "1") {
    $reloadArgs = @("--reload")
    Write-Host "[信息] 已开启热重载（JICHUANG_RELOAD=1）" -ForegroundColor Yellow
}

Write-Host "[信息] 正在启动 http://127.0.0.1:8765" -ForegroundColor Cyan
& $python.Path -m uvicorn app.main:app --host 127.0.0.1 --port 8765 @reloadArgs
