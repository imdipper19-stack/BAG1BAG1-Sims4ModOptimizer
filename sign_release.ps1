$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$signtool = Get-Command signtool.exe -ErrorAction SilentlyContinue
if (-not $signtool) {
    throw "signtool.exe was not found. Install Windows SDK and make sure signtool is in PATH."
}

$timestampUrl = $env:S4MO_TIMESTAMP_URL
if (-not $timestampUrl) {
    $timestampUrl = "http://timestamp.digicert.com"
}

$targets = @(
    (Join-Path $root "dist\Sims 4 Mod Optimizer.exe"),
    (Join-Path $root "dist\installer\Sims4ModOptimizerSetup.exe")
) | Where-Object { Test-Path -LiteralPath $_ }

if (-not $targets) {
    throw "No EXE files found to sign. Build the release first."
}

if ($env:S4MO_SIGN_PFX) {
    if (-not $env:S4MO_SIGN_PASSWORD) {
        throw "S4MO_SIGN_PASSWORD is required when S4MO_SIGN_PFX is set."
    }
    foreach ($target in $targets) {
        & $signtool.Source sign /fd SHA256 /tr $timestampUrl /td SHA256 /f $env:S4MO_SIGN_PFX /p $env:S4MO_SIGN_PASSWORD $target
    }
} elseif ($env:S4MO_SIGN_THUMBPRINT) {
    foreach ($target in $targets) {
        & $signtool.Source sign /fd SHA256 /tr $timestampUrl /td SHA256 /sha1 $env:S4MO_SIGN_THUMBPRINT $target
    }
} else {
    throw "Set S4MO_SIGN_PFX + S4MO_SIGN_PASSWORD or S4MO_SIGN_THUMBPRINT before signing."
}

Write-Host "Signed release files."
