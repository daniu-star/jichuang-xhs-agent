param(
    [switch]$Json,
    [switch]$Strict
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot
. (Join-Path $PSScriptRoot "_python.ps1")

# 统一控制台与 Python 的编码，避免中文诊断信息变成乱码（P1-12）。
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

# 优先使用 setup_windows.ps1 创建的 Windows 布局虚拟环境。
$venvWinPython = Join-Path $projectRoot ".venv-win\Scripts\python.exe"
if (Test-Path $venvWinPython) {
    $python = [pscustomobject]@{
        Path   = $venvWinPython
        Source = "venv-win"
        Hint   = ""
    }
} else {
    $python = Resolve-ProjectPython -ProjectRoot $projectRoot
}

$arguments = @("scripts\doctor.py")
if ($Json) { $arguments += "--json" }
if ($Strict) { $arguments += "--strict" }

if (-not $Json) {
    if ($python.Hint) {
        Write-Host "[提示] $($python.Hint)" -ForegroundColor Yellow
    }
    Write-Host "[信息] 诊断使用解释器: $($python.Path)（$($python.Source)）" -ForegroundColor Cyan
}

# Json 模式下只输出脚本自身的 JSON，宿主提示信息全部抑制。
& $python.Path @arguments
exit $LASTEXITCODE
