# 启动前检查 8765 上已有的服务是否真的可用。
# 不能只看端口是否 LISTENING：旧进程可能用系统 Python 启动，缺少采集依赖，
# 也可能还是旧代码。这里用 /api/health 做三项判断后，start.bat 才决定是否复用。

param(
    [int]$Port = 8765
)

$ErrorActionPreference = "Stop"
$baseUrl = "http://127.0.0.1:$Port"

$ownerPid = ""
try {
    $conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($conn) { $ownerPid = [string]$conn.OwningProcess }
} catch {
    # Get-NetTCPConnection 在部分 Windows 环境拿不到 PID；用 netstat 兜底。
}
if (-not $ownerPid) {
    try {
        $line = netstat -ano | Select-String -Pattern ":$Port\s+.*LISTENING" | Select-Object -First 1
        if ($line -and $line.Line -match "\s+(\d+)\s*$") { $ownerPid = $Matches[1] }
    } catch {
        # PID 只用于提示，拿不到不影响健康判断。
    }
}

try {
    $health = Invoke-RestMethod -Uri "$baseUrl/api/health" -TimeoutSec 5
} catch {
    Write-Host "[错误] 端口 $Port 已被占用，但 /api/health 无法访问。" -ForegroundColor Red
    Write-Host "       占用进程 PID：$ownerPid"
    Write-Host "       请关闭该进程后重新运行 start.bat。"
    exit 1
}

$missing = @()
if ($health.xhs -and $health.xhs.missing_dependencies) {
    $missing = @($health.xhs.missing_dependencies)
}
if ($missing.Count -gt 0) {
    Write-Host "[错误] 端口 $Port 上运行的是缺少采集依赖的旧进程。" -ForegroundColor Red
    Write-Host "       缺少：$($missing -join ', ')"
    Write-Host "       占用进程 PID：$ownerPid（不是由项目虚拟环境启动）"
    Write-Host "       这不是页面问题；请关闭该 Python 进程后重新运行 start.bat。"
    Write-Host "       如果重复出现，先运行 scripts\doctor.ps1 检查解释器。"
    exit 2
}

$current = $health.schema.current
$target = $health.schema.target
if ($null -ne $current -and $null -ne $target -and "$current" -ne "$target") {
    Write-Host "[错误] 端口 $Port 上运行的是旧代码：数据库结构 v$current，代码目标 v$target。" -ForegroundColor Red
    Write-Host "       占用进程 PID：$ownerPid"
    Write-Host "       请关闭该 Python 进程后重新运行 start.bat。"
    exit 3
}

Write-Host "[信息] 已有服务健康：$baseUrl" -ForegroundColor Green
exit 0
