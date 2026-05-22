$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Virtual environment not found. Run: py -3.14 -m venv .venv"
}

& $python -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")
& $python -m pip install pyinstaller

$asset = "s4mo/assets/sidebar_sims_group.png;s4mo/assets"
& $python -m PyInstaller `
    --name "Sims 4 Mod Optimizer" `
    --windowed `
    --onefile `
    --clean `
    --add-data $asset `
    --collect-submodules s4mo `
    --distpath (Join-Path $PSScriptRoot "dist") `
    --workpath (Join-Path $PSScriptRoot "build") `
    --specpath $PSScriptRoot `
    (Join-Path $PSScriptRoot "s4mo\app.py")

Write-Host "Built: dist\Sims 4 Mod Optimizer.exe"
