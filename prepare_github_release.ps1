$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Virtual environment not found. Run: py -3.12 -m venv .venv"
}

$version = & $python -c "import s4mo; print(s4mo.__version__)"
$releaseDir = Join-Path $root "dist\release"
$installerDir = Join-Path $root "dist\installer"
$installer = Join-Path $installerDir "Sims4ModOptimizerSetup.exe"

if (Test-Path -LiteralPath $installer) {
    Remove-Item -LiteralPath $installer -Force
}

& (Join-Path $root "build_exe.ps1") -SkipDependencyInstall
& (Join-Path $root "build_portable_release.ps1")

try {
    & (Join-Path $root "build_installer.ps1")
} catch {
    Write-Warning "Installer build skipped: $($_.Exception.Message)"
}

New-Item -ItemType Directory -Force -Path $releaseDir | Out-Null

$files = @()
$portable = Join-Path $releaseDir "Sims4ModOptimizer-portable-v$version.zip"
if (Test-Path -LiteralPath $portable) {
    $files += $portable
}
if (Test-Path -LiteralPath $installer) {
    $files += $installer
}

if (-not $files) {
    throw "No release artifacts found."
}

$checksumsPath = Join-Path $releaseDir "checksums.sha256"
if (Test-Path -LiteralPath $checksumsPath) {
    Remove-Item -LiteralPath $checksumsPath -Force
}
foreach ($file in $files) {
    $hash = Get-FileHash -LiteralPath $file -Algorithm SHA256
    "$($hash.Hash.ToLowerInvariant())  $(Split-Path -Leaf $file)" | Add-Content -Path $checksumsPath -Encoding ascii
}

$notesPath = Join-Path $releaseDir "release-notes-v$version.md"
@"
# Sims 4 Mod Optimizer v$version

Free Windows desktop tool for checking, optimizing, and safely managing The Sims 4 Mods folders.

## Download

- Prefer `Sims4ModOptimizerSetup.exe` when the installer is attached.
- Use `Sims4ModOptimizer-portable-v$version.zip` for a portable build.

## Safety

The app does not delete mods automatically. Disable actions move files into `_Disabled_By_S4MO`.

## Verify

Use `checksums.sha256` to verify downloaded files.
"@ | Set-Content -Path $notesPath -Encoding utf8

Write-Host "Prepared GitHub release artifacts in dist\release"
Write-Host "Tag: v$version"
Write-Host "Upload:"
foreach ($file in $files) {
    Write-Host " - $file"
}
Write-Host " - $checksumsPath"
Write-Host " - $notesPath"
