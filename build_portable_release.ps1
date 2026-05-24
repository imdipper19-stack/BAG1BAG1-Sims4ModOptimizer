$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"
$version = & $python -c "import s4mo; print(s4mo.__version__)"
$dist = Join-Path $root "dist"
$exePath = Join-Path $dist "Sims 4 Mod Optimizer.exe"
$releaseDir = Join-Path $dist "release"
$zipPath = Join-Path $releaseDir "Sims4ModOptimizer-portable-v$version.zip"

if (-not (Test-Path -LiteralPath $exePath)) {
    & (Join-Path $root "build_exe.ps1") -SkipDependencyInstall
}

New-Item -ItemType Directory -Force -Path $releaseDir | Out-Null
if (Test-Path -LiteralPath $zipPath) {
    Remove-Item -LiteralPath $zipPath -Force
}

$temp = Join-Path $releaseDir "Sims4ModOptimizer-portable"
if (Test-Path -LiteralPath $temp) {
    Remove-Item -Recurse -Force -LiteralPath $temp
}
New-Item -ItemType Directory -Force -Path $temp | Out-Null

Copy-Item -LiteralPath $exePath -Destination (Join-Path $temp "Sims 4 Mod Optimizer.exe")
Copy-Item -LiteralPath (Join-Path $root "README.md") -Destination (Join-Path $temp "README.txt")

Compress-Archive -LiteralPath $temp -DestinationPath $zipPath -CompressionLevel Optimal
Remove-Item -Recurse -Force -LiteralPath $temp

Write-Host "Built: dist\release\Sims4ModOptimizer-portable-v$version.zip"
