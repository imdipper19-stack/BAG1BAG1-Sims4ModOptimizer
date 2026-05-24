# Release Checklist

## Before Release

- Update `s4mo.__version__`.
- Run tests.
- Build portable release.
- Build installer when Inno Setup is available.
- Sign EXE and installer when a certificate is available.
- Prepare checksums.
- Check `docs/PRIVACY.md` and `docs/SUPPORT.md`.
- Publish GitHub Release.
- Check update detection from the app.

## Commands

```powershell
.\.venv\Scripts\python.exe -m compileall -q s4mo tests tools
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\prepare_github_release.ps1
```

Optional:

```powershell
.\build_installer.ps1
.\sign_release.ps1
.\publish_github_release.ps1
```

## GitHub Release Assets

Required:

```text
Sims4ModOptimizer-portable-vX.Y.Z.zip
checksums.sha256
```

Recommended:

```text
Sims4ModOptimizerSetup.exe
```

## Free Product Note

This project does not use license keys or activation. The release is free for all Sims players.
