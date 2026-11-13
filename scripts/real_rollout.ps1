# 真实联调引导脚本：按顺序做「检查 → 探测 → 只读采集 → 只读灰度 → 发布指引」。
#
# 用法（项目根目录，或在任意位置用绝对路径）：
#   pwsh -File scripts\real_rollout.ps1 -Step check
#   pwsh -File scripts\real_rollout.ps1 -Step dry
#   pwsh -File scripts\real_rollout.ps1 -Step collect -Keyword "通勤穿搭" -Limit 3
#   pwsh -File scripts\real_rollout.ps1 -Step readonly
#   pwsh -File scripts\real_rollout.ps1 -Step all -Keyword "通勤穿搭"
#
# 原则：不会自动发布。真实发布最后一步必须你本人在浏览器里点确认。
# 每一步的输出都会写进 验收记录\real-rollout\ 作为证据。
param(
    [ValidateSet("check", "dry", "collect", "readonly", "publish-help", "all")]
    [string]$Step = "all",
    [string]$Keyword = "",
    [int]$Limit = 3,
    [switch]$Yes
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot
. (Join-Path $PSScriptRoot "_python.ps1")

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"

$python = Resolve-ProjectPython -ProjectRoot $projectRoot
Write-Host "[信息] 解释器: $($python.Path)（$($python.Source)）" -ForegroundColor Cyan
if ($python.Source -eq "system") {
    Write-Host "[警告] 当前用系统 Python，Spider 依赖可能缺失；建议先运行 scripts\setup_windows.ps1。" -ForegroundColor Yellow
}

$logDir = Join-Path $projectRoot "验收记录\real-rollout"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"

function Invoke-Step {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$ScriptPath,
        [string[]]$Arguments = @()
    )
    $logPath = Join-Path $logDir ("{0}-{1}.log" -f $Name, $stamp)
    Write-Host ""
    Write-Host ("==== {0} ====" -f $Name) -ForegroundColor Cyan
    $output = & $python.Path $ScriptPath @Arguments 2>&1
    $code = $LASTEXITCODE
    $output | ForEach-Object { $_.ToString() } | Set-Content -Path $logPath -Encoding UTF8
    $output | ForEach-Object { Write-Host $_.ToString() }
    Write-Host ("[结果] {0} 退出码 {1}；日志 {2}" -f $Name, $code, $logPath) -ForegroundColor DarkGray
    return [pscustomobject]@{ Code = $code; Output = ($output | Out-String); Log = $logPath }
}

function Confirm-Action {
    param([Parameter(Mandatory = $true)][string]$Message)
    if ($Yes) { return $true }
    $answer = Read-Host ("{0}  继续请输 y，取消直接回车" -f $Message)
    return ($answer -match '^(y|yes|Y|YES)$')
}

function Stop-WithHint {
    param([string]$Message)
    Write-Host ""
    Write-Host "[停止] $Message" -ForegroundColor Red
    Write-Host "       处理完再重新执行同一条命令即可。详见《真实联调操作卡.md》。" -ForegroundColor Yellow
    exit 1
}

function Invoke-Check {
    $result = Invoke-Step -Name "check-解释器与Cookie字段" -ScriptPath "scripts\verify_real_ready.py"
    if ($result.Code -eq 0 -or $result.Code -eq 4) {
        Write-Host "[通过] 前置条件满足（退出码 $($result.Code)；4 表示登录态尚未验证）" -ForegroundColor Green
        return $true
    }
    return $false
}

function Invoke-Dry {
    $online = Invoke-Step -Name "dry-在线登录态探测" -ScriptPath "scripts\verify_real_ready.py" -Arguments @("--online")
    if ($online.Code -ne 0) {
        Write-Host "[注意] 在线检测未通过（退出码 $($online.Code)），看上面【4. 在线探测】的原因。" -ForegroundColor Yellow
        if (-not (Confirm-Action "仍要尝试 --dry-run 吗？")) { exit 1 }
    }
    $dry = Invoke-Step -Name "dry-只读能力探测" -ScriptPath "scripts\real_readonly_smoke.py" -Arguments @("--dry-run")
    if ($dry.Code -eq 0) {
        Write-Host "[通过] 真实采集前置条件就绪（--dry-run 退出码 0，未写库、未采集）。" -ForegroundColor Green
        return $true
    }
    Write-Host "[未就绪] --dry-run 退出码 $($dry.Code)（2=未就绪 不是崩溃；看上面四项能力事实）。" -ForegroundColor Yellow
    return $false
}

function Invoke-Collect {
    if (-not $Keyword) {
        Stop-WithHint "Step=collect 需要 -Keyword，例如：-Keyword `"通勤穿搭`""
    }
    if (-not (Confirm-Action "将真实请求小红书一次搜索（只读、limit=$Limit），是否继续？")) {
        Write-Host "[跳过] 已取消真实采集。" -ForegroundColor Yellow
        return $false
    }
    $result = Invoke-Step -Name "collect-真实只读采集" -ScriptPath "scripts\real_readonly_smoke.py" -Arguments @("--keyword", $Keyword, "--limit", "$Limit")
    if ($result.Code -eq 0) {
        Write-Host "[成功] 真实只读采集通过。" -ForegroundColor Green
        return $true
    }
    Write-Host "[未完成] 采集退出码 $($result.Code)（3=按分类停止，常见原因是登录过期）；看 collect 日志与 payload。" -ForegroundColor Yellow
    return $false
}

function Invoke-ReadonlyGray {
    if (-not (Confirm-Action "将运行沙盒只读灰度（本地模拟站，不访问真实平台），是否继续？")) {
        Write-Host "[跳过] 已取消只读灰度。" -ForegroundColor Yellow
        return $false
    }
    $evidence = Join-Path $logDir ("gray-evidence-{0}.json" -f $stamp)
    $env:XHS_GRAY_MODE = "readonly"
    $result = Invoke-Step -Name "readonly-沙盒灰度" -ScriptPath "scripts\gray_run.py" -Arguments @("--evidence", $evidence)
    Remove-Item Env:XHS_GRAY_MODE -ErrorAction SilentlyContinue
    if ($result.Code -eq 0) {
        Write-Host "[通过] 只读灰度完成：发布 0 次，证据 $evidence" -ForegroundColor Green
        return $true
    }
    return $false
}

function Show-PublishHelp {
    Write-Host ""
    Write-Host "==== 真实发布（必须你本人在场，脚本不会自动执行）====" -ForegroundColor Cyan
    Write-Host @"
1) 确认 .env：ENABLE_XHS_PUBLISH=true、XHS_GRAY_MODE=publish（先改完再启动服务）。
2) 启动服务并打开工作台：  pwsh -File scripts\start.ps1  →  http://127.0.0.1:8765
3) 工作台「发布」页：选内容任务 → 「发布前检查」（11 项闸门必须全绿）
   → 「准备发布」（只填表，不点发布）→ 核对账号、标题、正文、图片、话题
   → 你在浏览器里点「确认发布」这一次，才会真的发出去。
4) 结果未知时系统不会自动重发；先到小红书创作者中心确认，再在页面上「记录结果」。
5) 发布后 24h / 72h / 168h 回填数据（发布页「回填」），用
   scripts\py.cmd scripts\period_evidence.py --task recovery --note "…"
   留证。
安全边界：灰度 readonly 下任何发布都会被拒绝；沙盒模式下即使点确认也只写本地模拟站。
"@
}

Write-Host "================================================================" -ForegroundColor Cyan
Write-Host " 真实联调引导（Step=$Step，关键词=$Keyword，limit=$Limit）" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan

switch ($Step) {
    "check" {
        if (-not (Invoke-Check)) { exit 2 }
    }
    "dry" {
        if (-not (Invoke-Check)) { exit 2 }
        if (-not (Invoke-Dry)) { exit 2 }
    }
    "collect" {
        if (-not (Invoke-Check)) { exit 2 }
        if (-not (Invoke-Dry)) { exit 3 }
        Invoke-Collect | Out-Null
    }
    "readonly" {
        Invoke-ReadonlyGray | Out-Null
        Show-PublishHelp
    }
    "publish-help" {
        Show-PublishHelp
    }
    "all" {
        if (-not (Invoke-Check)) { exit 2 }
        if (-not (Invoke-Dry)) { exit 2 }
        if ($Keyword) {
            if (-not (Invoke-Collect)) { exit 3 }
        } else {
            Write-Host "[跳过] 未提供 -Keyword，跳过真实采集；需要时加 -Keyword `"关键词`"。" -ForegroundColor Yellow
        }
        Invoke-ReadonlyGray | Out-Null
        Show-PublishHelp
    }
}

Write-Host ""
Write-Host "[完成] 本步骤结束；证据与日志在 验收记录\real-rollout\" -ForegroundColor Green
