$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"
$version = & $python -c "import s4mo; print(s4mo.__version__)"
$exePath = Join-Path $root "dist\Sims 4 Mod Optimizer.exe"
$issPath = Join-Path $root "installer\s4mo.iss"
$isccCommand = Get-Command iscc -ErrorAction SilentlyContinue
$isccPath = if ($isccCommand) { $isccCommand.Source } else { $null }

if (-not $isccPath) {
    $commonPaths = @(
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
        "${env:ProgramFiles(x86)}\Inno Setup 5\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 5\ISCC.exe"
    )
    $isccPath = $commonPaths | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
}

if (-not (Test-Path -LiteralPath $exePath)) {
    & (Join-Path $root "build_exe.ps1")
}

if (-not $isccPath) {
    throw "Inno Setup Compiler was not found. Install Inno Setup 6 and run this script again: https://jrsoftware.org/isinfo.php"
}

& $isccPath "/DMyAppVersion=$version" $issPath
Write-Host "Built: dist\installer\Sims4ModOptimizerSetup.exe"
