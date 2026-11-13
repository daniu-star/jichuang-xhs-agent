$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot
. (Join-Path $PSScriptRoot "_python.ps1")

# 统一控制台与 Python 的编码，避免中文输出变成乱码
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

$python = Resolve-ProjectPython -ProjectRoot $projectRoot
if ($python.Hint) {
    Write-Host "[提示] $($python.Hint)" -ForegroundColor Yellow
}
Write-Host "[信息] 安装使用解释器: $($python.Path)（$($python.Source)）" -ForegroundColor Cyan

& $python.Path -m pip install --upgrade pip
& $python.Path -m pip install -r requirements.txt
& $python.Path -m pip install -r "vendor\Spider_XHS\requirements.txt"
& $python.Path -m playwright install chromium

Push-Location "vendor\Spider_XHS"
npm install
Pop-Location

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

Write-Host ""
Write-Host "[信息] 安装完成，正在执行运行前诊断..." -ForegroundColor Cyan
& $python.Path "scripts\doctor.py"

Write-Host ""
Write-Host "安装完成。请按需编辑 .env，然后运行 scripts\start.ps1" -ForegroundColor Green
