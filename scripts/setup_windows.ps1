param(
    [string]$VenvPath = ".venv-win",
    [switch]$WithDev,
    [switch]$SkipVendor,
    [switch]$SkipBrowsers,
    [switch]$SkipNpm,
    [switch]$Json
)

# 即创 Windows 可复现环境安装脚本（任务 V2-0-02）：
# - 只创建 Windows 布局虚拟环境（默认 .venv-win），绝不覆盖现有 Linux 布局 .venv；
# - 依次安装 requirements、可选 requirements-dev、vendor/Spider_XHS 依赖、Chromium；
# - 安装后用 venv 内的 Python 校验导入，并运行 doctor --json 汇总环境状态；
# - 网络失败等无法验证的步骤标记为「未验证」，退出码与 JSON 中如实体现。
#
# 用法示例：
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup_windows.ps1
#   powershell ... -File scripts\setup_windows.ps1 -Json -WithDev
#   powershell ... -File scripts\setup_windows.ps1 -SkipBrowsers -SkipNpm
#
# 退出码：
#   0 环境创建成功且核心依赖/采集依赖导入通过（可能含未验证的可选步骤）
#   1 虚拟环境创建失败，或核心/采集依赖导入失败
#   2 未找到可用的系统 Python

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

# 统一控制台与 Python 的编码，避免中文输出乱码（P1-12）。
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

$script:Steps = New-Object System.Collections.ArrayList
$script:Unverified = New-Object System.Collections.ArrayList
$script:NextActions = @()
$script:ImportResult = $null
$script:DoctorSummary = $null
$script:Created = $false
$script:VenvRoot = ""
$script:VenvPython = ""

function Add-Step {
    param(
        [string]$Name,
        [string]$Status,
        [string]$Detail,
        [string]$Command = ""
    )
    $entry = [pscustomobject][ordered]@{
        name    = $Name
        status  = $Status
        detail  = $Detail
        command = $Command
    }
    [void]$script:Steps.Add($entry)
    if ($Status -eq "unverified") {
        [void]$script:Unverified.Add($Name)
    }
    if ($Json) {
        return
    }
    switch ($Status) {
        "ok" { $prefix = "[正常]"; $color = "Green" }
        "skipped" { $prefix = "[跳过]"; $color = "DarkGray" }
        "unverified" { $prefix = "[未验证]"; $color = "Yellow" }
        default { $prefix = "[错误]"; $color = "Red" }
    }
    Write-Host ("{0} {1}：{2}" -f $prefix, $Name, $Detail) -ForegroundColor $color
}

function Invoke-Native {
    # 统一执行原生命令：Json 模式静默（保证标准输出只有 JSON），人类模式实时显示。
    param([scriptblock]$Action)
    if ($Json) {
        & $Action *> $null
    } else {
        & $Action 2>&1 | Out-Host
    }
    return $LASTEXITCODE
}

function Complete-Setup {
    param(
        [int]$ExitCode,
        [string]$Status,
        [string]$ErrorText = ""
    )
    $result = [ordered]@{
        tool         = "setup_windows"
        format       = "jichuang.setup/1"
        generated_at = (Get-Date).ToUniversalTime().ToString("o")
        project_root = $projectRoot
        venv         = [ordered]@{
            path    = $script:VenvRoot
            python  = $script:VenvPython
            created = $script:Created
        }
        options      = [ordered]@{
            with_dev      = $WithDev.IsPresent
            skip_vendor   = $SkipVendor.IsPresent
            skip_browsers = $SkipBrowsers.IsPresent
            skip_npm      = $SkipNpm.IsPresent
        }
        imports      = $script:ImportResult
        doctor       = $script:DoctorSummary
        steps        = @($script:Steps)
        unverified   = @($script:Unverified)
        status       = $Status
        exit_code    = $ExitCode
        next_actions = @($script:NextActions)
        error        = $ErrorText
    }
    if ($Json) {
        $result | ConvertTo-Json -Depth 8
    } else {
        Write-Host ""
        Write-Host "===== 安装结果 =====" -ForegroundColor Cyan
        Write-Host ("状态：{0}；未验证步骤：{1} 项" -f $Status, $script:Unverified.Count)
        if ($ErrorText) {
            Write-Host ("[错误] {0}" -f $ErrorText) -ForegroundColor Red
        }
        if ($script:DoctorSummary -ne $null) {
            Write-Host ("[信息] doctor 摘要：exit={0}；环境状态={1}" -f $script:DoctorSummary.exit_code, $script:DoctorSummary.summary.status) -ForegroundColor Cyan
        }
        foreach ($action in $script:NextActions) {
            Write-Host ("[下一步] {0}" -f $action) -ForegroundColor Cyan
        }
    }
    exit $ExitCode
}

# ---------- 1. 选择基础 Python ----------
$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCommand) {
    $script:NextActions = @("安装 Python 3.11+（勾选 Add python.exe to PATH）后重新运行本脚本")
    Complete-Setup 2 "failed" "未找到 python 解释器，无法创建虚拟环境"
}
$basePython = $pythonCommand.Source
Add-Step "python.base" "ok" ("基础解释器：{0}" -f $basePython) "python -m venv <venv>"

# ---------- 2. 解析/创建虚拟环境 ----------
if ([System.IO.Path]::IsPathRooted($VenvPath)) {
    $script:VenvRoot = [System.IO.Path]::GetFullPath($VenvPath)
} else {
    $script:VenvRoot = [System.IO.Path]::GetFullPath((Join-Path $projectRoot $VenvPath))
}
$script:VenvPython = Join-Path $script:VenvRoot "Scripts\python.exe"

$legacyVenvDir = [System.IO.Path]::GetFullPath((Join-Path $projectRoot ".venv"))
$legacyLinuxPython = Join-Path $legacyVenvDir "bin\python"
$legacyWindowsPython = Join-Path $legacyVenvDir "Scripts\python.exe"
if (($script:VenvRoot -eq $legacyVenvDir) -and (Test-Path $legacyLinuxPython) -and (-not (Test-Path $legacyWindowsPython))) {
    $script:NextActions = @("使用默认路径重新运行：scripts\setup_windows.ps1（默认 .venv-win，不会覆盖 .venv）", "如需重建 .venv，请人工确认并先备份后删除旧目录")
    Complete-Setup 1 "failed" "目标 .venv 是 Linux/macOS 布局，脚本拒绝覆盖；请使用默认 .venv-win"
}

if (Test-Path $script:VenvRoot) {
    if (Test-Path $script:VenvPython) {
        Add-Step "venv.create" "ok" ("复用已有 Windows 虚拟环境：{0}" -f $script:VenvRoot)
    } else {
        $script:NextActions = @("检查该目录是否被其它程序占用，或换一个 -VenvPath 重新运行")
        Complete-Setup 1 "failed" ("目录已存在但不是可用的 Windows venv：{0}（脚本不会删除或覆盖）" -f $script:VenvRoot)
    }
} else {
    if (-not $Json) {
        Write-Host ("[信息] 创建 Windows 虚拟环境：{0}" -f $script:VenvRoot) -ForegroundColor Cyan
    }
    & $basePython -m venv $script:VenvRoot
    if (($LASTEXITCODE -ne 0) -or (-not (Test-Path $script:VenvPython))) {
        Add-Step "venv.create" "failed" ("创建虚拟环境失败，退出码 {0}" -f $LASTEXITCODE)
        $script:NextActions = @("确认磁盘空间与目录写权限后重试", "如 python -m venv 不可用，请安装完整版 Python 3.11+")
        Complete-Setup 1 "failed" "虚拟环境创建失败"
    }
    $script:Created = $true
    Add-Step "venv.create" "ok" ("已创建 Windows 虚拟环境：{0}" -f $script:VenvRoot)
}

# ---------- 3. pip 与依赖安装 ----------
$pipCode = Invoke-Native { & $script:VenvPython -m pip install --upgrade pip }
if ($pipCode -eq 0) {
    Add-Step "pip.upgrade" "ok" "pip 已升级"
} else {
    Add-Step "pip.upgrade" "unverified" ("pip 升级失败（退出码 {0}），可能是网络问题；继续安装依赖" -f $pipCode)
}

$pipCode = Invoke-Native { & $script:VenvPython -m pip install -r requirements.txt }
if ($pipCode -eq 0) {
    Add-Step "pip.requirements" "ok" "requirements.txt 安装完成"
} else {
    Add-Step "pip.requirements" "unverified" ("pip 安装 requirements.txt 失败（退出码 {0}）：可能是网络不可达或依赖冲突，请重试或离线安装" -f $pipCode)
}

if ($WithDev) {
    if (Test-Path "requirements-dev.txt") {
        $pipCode = Invoke-Native { & $script:VenvPython -m pip install -r requirements-dev.txt }
        if ($pipCode -eq 0) {
            Add-Step "pip.requirements_dev" "ok" "requirements-dev.txt 安装完成（含 pytest 与 httpx2）"
        } else {
            Add-Step "pip.requirements_dev" "unverified" ("pip 安装 requirements-dev.txt 失败（退出码 {0}）" -f $pipCode)
        }
    } else {
        Add-Step "pip.requirements_dev" "failed" "requirements-dev.txt 不存在"
    }
} else {
    Add-Step "pip.requirements_dev" "skipped" "未指定 -WithDev，跳过测试依赖"
}

$vendorRequirements = Join-Path $projectRoot "vendor\Spider_XHS\requirements.txt"
if ($SkipVendor) {
    Add-Step "pip.vendor" "skipped" "显式跳过 Spider_XHS 依赖（-SkipVendor）"
} elseif (-not (Test-Path $vendorRequirements)) {
    Add-Step "pip.vendor" "failed" ("缺少 Spider_XHS 依赖清单：{0}" -f $vendorRequirements)
} else {
    $pipCode = Invoke-Native { & $script:VenvPython -m pip install -r $vendorRequirements }
    if ($pipCode -eq 0) {
        Add-Step "pip.vendor" "ok" "vendor/Spider_XHS/requirements.txt 安装完成"
    } else {
        Add-Step "pip.vendor" "unverified" ("pip 安装 Spider_XHS 依赖失败（退出码 {0}）：网络不可达时该步骤未验证；请重试或离线安装" -f $pipCode)
    }
}

# ---------- 4. Playwright Chromium ----------
$browsersRoot = ""
if ($env:LOCALAPPDATA) {
    $browsersRoot = Join-Path $env:LOCALAPPDATA "ms-playwright"
}
$chromiumDirs = @()
if ($browsersRoot -and (Test-Path $browsersRoot)) {
    $chromiumDirs = @(Get-ChildItem -Path $browsersRoot -Directory -Filter "chromium*" -ErrorAction SilentlyContinue)
}
if ($SkipBrowsers) {
    Add-Step "playwright.browsers" "skipped" "显式跳过 Chromium 下载（-SkipBrowsers）"
} elseif ($chromiumDirs.Count -gt 0) {
    Add-Step "playwright.browsers" "skipped" ("已安装 Chromium（{0}），跳过下载" -f $chromiumDirs[0].Name)
} else {
    $playwrightCode = Invoke-Native { & $script:VenvPython -m playwright install chromium }
    if ($playwrightCode -eq 0) {
        Add-Step "playwright.browsers" "ok" "Chromium 安装完成"
    } else {
        Add-Step "playwright.browsers" "unverified" ("Chromium 下载失败（退出码 {0}）：网络不可达时该步骤未验证" -f $playwrightCode)
    }
}

# ---------- 5. vendor/Spider_XHS 的 npm 依赖（可选） ----------
$vendorDir = Join-Path $projectRoot "vendor\Spider_XHS"
$vendorNodeModules = Join-Path $vendorDir "node_modules"
$npmCommand = Get-Command npm -ErrorAction SilentlyContinue
if ($SkipNpm) {
    Add-Step "npm.vendor" "skipped" "显式跳过 npm install（-SkipNpm）"
} elseif (-not (Test-Path $vendorDir)) {
    Add-Step "npm.vendor" "skipped" "vendor/Spider_XHS 不存在，跳过 npm"
} elseif (Test-Path $vendorNodeModules) {
    Add-Step "npm.vendor" "skipped" "vendor/Spider_XHS/node_modules 已存在，跳过 npm install"
} elseif (-not $npmCommand) {
    Add-Step "npm.vendor" "skipped" "未安装 Node.js/npm；仅影响依赖 Node 的采集脚本"
} else {
    Push-Location $vendorDir
    try {
        $npmCode = Invoke-Native { & npm install }
    } finally {
        Pop-Location
    }
    if ($npmCode -eq 0) {
        Add-Step "npm.vendor" "ok" "vendor/Spider_XHS npm install 完成"
    } else {
        Add-Step "npm.vendor" "unverified" ("npm install 失败（退出码 {0}）：网络不可达时该步骤未验证" -f $npmCode)
    }
}

# ---------- 6. 导入校验（用虚拟环境自己的解释器） ----------
$checkFile = Join-Path $env:TEMP ("jichuang_setup_check_{0}.py" -f $PID)
$checkScript = @'
import importlib.util
import json

groups = {
    "core": ["fastapi", "uvicorn", "pydantic", "dotenv", "requests", "yaml", "playwright", "multipart"],
    "spider": ["curl_cffi", "execjs", "loguru", "retry", "openpyxl", "aiohttp", "cv2", "numpy", "qrcode"],
    "dev": ["pytest", "httpx2"],
}
missing = {
    group: [name for name in names if importlib.util.find_spec(name) is None]
    for group, names in groups.items()
}
print(json.dumps({"missing": missing, "ok": all(not items for items in missing.values())}, ensure_ascii=False))
'@
Set-Content -Path $checkFile -Value $checkScript -Encoding UTF8
$checkOutput = & $script:VenvPython $checkFile
$checkCode = $LASTEXITCODE
Remove-Item -Path $checkFile -ErrorAction SilentlyContinue

$importResult = $null
if ($checkCode -eq 0) {
    try {
        $importResult = $checkOutput | ConvertFrom-Json
    } catch {
        $importResult = $null
    }
}
if ($importResult -eq $null) {
    Add-Step "imports.check" "failed" ("无法执行导入校验（退出码 {0}）" -f $checkCode)
    $script:NextActions = @("检查虚拟环境是否可用：$script:VenvPython -c ""import fastapi""", "重新运行本脚本或手动 pip install -r requirements.txt")
    Complete-Setup 1 "failed" "导入校验脚本执行失败"
}
$script:ImportResult = $importResult

$coreMissing = @($importResult.missing.core)
$spiderMissing = @($importResult.missing.spider)
$devMissing = @($importResult.missing.dev)

if ($coreMissing.Count -gt 0) {
    Add-Step "imports.core" "failed" ("核心依赖导入失败：" + ($coreMissing -join ", "))
} else {
    Add-Step "imports.core" "ok" "核心依赖导入成功（8 个）"
}
if ($SkipVendor) {
    Add-Step "imports.spider" "skipped" "已跳过 Spider_XHS 依赖安装"
} elseif ($spiderMissing.Count -gt 0) {
    Add-Step "imports.spider" "unverified" ("Spider_XHS 依赖导入失败：" + ($spiderMissing -join ", ") + "（网络安装未验证）")
} else {
    Add-Step "imports.spider" "ok" "Spider_XHS 依赖导入成功（9 个）"
}
if ($WithDev) {
    if ($devMissing.Count -gt 0) {
        Add-Step "imports.dev" "unverified" ("测试依赖导入失败：" + ($devMissing -join ", "))
    } else {
        Add-Step "imports.dev" "ok" "测试依赖导入成功（pytest、httpx2）"
    }
} else {
    Add-Step "imports.dev" "skipped" "未指定 -WithDev，跳过测试依赖校验"
}

# ---------- 7. doctor 汇总（不阻断安装流程） ----------
$doctorOutput = & $script:VenvPython "scripts\doctor.py" --json
$doctorCode = $LASTEXITCODE
$doctorParsed = $null
try {
    $doctorParsed = $doctorOutput | ConvertFrom-Json
} catch {
    $doctorParsed = $null
}
if ($doctorParsed -eq $null) {
    Add-Step "doctor" "unverified" ("doctor --json 输出无法解析（退出码 {0}）" -f $doctorCode)
} else {
    $script:DoctorSummary = [ordered]@{
        exit_code = $doctorCode
        summary   = $doctorParsed.summary
        readiness = $doctorParsed.readiness
    }
    if ($doctorCode -eq 1) {
        Add-Step "doctor" "failed" "doctor 检出阻断错误，请运行 python scripts\doctor.py 查看明细"
    } elseif ($doctorCode -eq 0) {
        Add-Step "doctor" "ok" "doctor：环境正常"
    } else {
        Add-Step "doctor" "ok" ("doctor：退出码 {0}（警告或真实能力未就绪，属预期；详见 doctor --json）" -f $doctorCode)
    }
}

# ---------- 8. 汇总与下一步 ----------
if ($coreMissing.Count -gt 0) {
    $status = "failed"
    $exitCode = 1
} elseif ($spiderMissing.Count -gt 0) {
    $status = "degraded"
    $exitCode = 1
} elseif ($script:Unverified.Count -gt 0) {
    $status = "degraded"
    $exitCode = 0
} else {
    $status = "ok"
    $exitCode = 0
}

$script:NextActions = @(
    "编辑 .env（可复制 .env.example）：配置 XHS_COOKIES 或 XHS_COOKIE_FILE；默认 ENABLE_XHS_PUBLISH=false",
    ("运行诊断：{0} scripts\doctor.py --json" -f $script:VenvPython),
    ("启动服务：{0} -m uvicorn app.main:app --host 127.0.0.1 --port 8765" -f $script:VenvPython),
    "scripts\_python.ps1 仍只识别 .venv；如需让 start/doctor 包装脚本默认使用 .venv-win，请由 Lead 统一调整包装脚本"
)
if ($script:Unverified.Count -gt 0) {
    $script:NextActions += "存在未验证步骤：请检查网络后重试本脚本（pip 使用镜像：-i https://pypi.tuna.tsinghua.edu.cn/simple）"
}

Complete-Setup $exitCode $status
