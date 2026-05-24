# Code Signing

Code signing is optional for development builds, but recommended for public Windows releases.

Without signing, Windows SmartScreen can show an unknown publisher warning.

## Requirements

- Windows SDK with `signtool.exe`
- Code signing certificate

Supported signing modes:

- PFX file: `S4MO_SIGN_PFX` + `S4MO_SIGN_PASSWORD`
- Certificate store thumbprint: `S4MO_SIGN_THUMBPRINT`

## Sign With PFX

```powershell
$env:S4MO_SIGN_PFX="C:\certs\s4mo.pfx"
$env:S4MO_SIGN_PASSWORD="your-password"
.\sign_release.ps1
```

## Sign With Thumbprint

```powershell
$env:S4MO_SIGN_THUMBPRINT="CERT_THUMBPRINT_HERE"
.\sign_release.ps1
```

## Timestamp

Default timestamp server:

```text
http://timestamp.digicert.com
```

Override:

```powershell
$env:S4MO_TIMESTAMP_URL="http://timestamp.sectigo.com"
```

## Files Signed

The script signs files that exist:

```text
dist\Sims 4 Mod Optimizer.exe
dist\installer\Sims4ModOptimizerSetup.exe
```

The script cannot sign anything unless a real certificate is available.
