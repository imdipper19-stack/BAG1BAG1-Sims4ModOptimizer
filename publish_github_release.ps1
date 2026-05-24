$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"
$version = & $python -c "import s4mo; print(s4mo.__version__)"
$releaseDir = Join-Path $root "dist\release"
$tag = "v$version"
$repo = "imdipper19-stack/BAG1BAG1-Sims4ModOptimizer"

$gh = Get-Command gh -ErrorAction SilentlyContinue
if (-not $gh) {
    throw "GitHub CLI was not found. Install it from https://cli.github.com/ or upload artifacts manually."
}

& (Join-Path $root "prepare_github_release.ps1")

$assets = @(
    (Join-Path $releaseDir "Sims4ModOptimizer-portable-v$version.zip"),
    (Join-Path $releaseDir "checksums.sha256")
) | Where-Object { Test-Path -LiteralPath $_ }

$installer = Join-Path $root "dist\installer\Sims4ModOptimizerSetup.exe"
if (Test-Path -LiteralPath $installer) {
    $assets += $installer
}

$notes = Join-Path $releaseDir "release-notes-v$version.md"

$releaseExists = $false
try {
    & gh release view $tag --repo $repo *> $null
    if ($LASTEXITCODE -eq 0) {
        $releaseExists = $true
    }
} catch {
    $releaseExists = $false
}

if ($releaseExists) {
    & gh release upload $tag @assets --repo $repo --clobber
    & gh release edit $tag --repo $repo --title "Sims 4 Mod Optimizer $tag" --notes-file $notes
    Write-Host "Updated GitHub Release: $tag"
} else {
    & gh release create $tag @assets --repo $repo --title "Sims 4 Mod Optimizer $tag" --notes-file $notes
    Write-Host "Published GitHub Release: $tag"
}
