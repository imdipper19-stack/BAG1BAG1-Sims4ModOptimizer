param(
    [switch]$SkipDependencyInstall
)

$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Virtual environment not found. Run: py -3.12 -m venv .venv"
}

Get-Process | Where-Object { $_.ProcessName -eq "Sims 4 Mod Optimizer" } | Stop-Process -Force
Start-Sleep -Milliseconds 500

if (-not $SkipDependencyInstall) {
    & $python -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")
    & $python -m pip install pyinstaller
}

# Determine icon path (optional — skip if not present)
$iconPath = Join-Path $PSScriptRoot "s4mo\assets\icon.ico"
$iconArg  = if (Test-Path -LiteralPath $iconPath) { @("--icon", $iconPath) } else { @() }

# Data files: assets + data JSON rules
$assetArg      = "s4mo/assets;s4mo/assets"
$dataRulesArg  = "s4mo/data/rules.json;s4mo/data"
$dataCatsArg   = "s4mo/data/categories.json;s4mo/data"
$dataRiskArg   = "s4mo/data/risk_keywords.json;s4mo/data"

& $python -m PyInstaller `
    --name "Sims 4 Mod Optimizer" `
    --windowed `
    --onefile `
    --clean `
    --add-data $assetArg `
    --add-data $dataRulesArg `
    --add-data $dataCatsArg `
    --add-data $dataRiskArg `
    @iconArg `
    --collect-submodules s4mo `
    --distpath (Join-Path $PSScriptRoot "dist") `
    --workpath (Join-Path $PSScriptRoot "build") `
    --specpath $PSScriptRoot `
    (Join-Path $PSScriptRoot "s4mo\app.py")

Write-Host "Built: dist\Sims 4 Mod Optimizer.exe"
