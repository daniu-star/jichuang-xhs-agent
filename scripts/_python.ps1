# scripts/*.ps1 共用的 Python 解释器发现逻辑。
# 约定：项目虚拟环境优先；找不到时明确回退到系统 Python，并说明回退原因。

function Resolve-ProjectPython {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot
    )

    $windowsVenv = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
    if (Test-Path $windowsVenv) {
        return [pscustomobject]@{
            Path   = $windowsVenv
            Source = "venv"
            Hint   = ""
        }
    }

    # scripts/setup_windows.ps1 创建的 Windows 虚拟环境（不覆盖可能存在的 .venv）。
    $setupVenv = Join-Path $ProjectRoot ".venv-win\Scripts\python.exe"
    if (Test-Path $setupVenv) {
        return [pscustomobject]@{
            Path   = $setupVenv
            Source = "venv-win"
            Hint   = ""
        }
    }

    # .venv\bin\python 来自 Linux/macOS 布局，在 Windows 下不可执行，只提示不采用。
    $hint = ""
    $linuxVenv = Join-Path $ProjectRoot ".venv\bin\python"
    if (Test-Path $linuxVenv) {
        $hint = "检测到 .venv\bin\python：这是 Linux/macOS 布局的虚拟环境，Windows 下无法执行。" +
                "将改用系统 Python；如需独立环境请删除 .venv 后重新执行 scripts\setup.ps1。"
    }

    $command = Get-Command python -ErrorAction SilentlyContinue
    if (-not $command) {
        throw "未找到 python 解释器。请安装 Python 3.11+ 后重新执行 scripts\setup.ps1。"
    }

    return [pscustomobject]@{
        Path   = $command.Source
        Source = "system"
        Hint   = $hint
    }
}
