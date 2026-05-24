# GitHub Releases Update Flow

Sims 4 Mod Optimizer is a free product. Updates are distributed through GitHub Releases.

## Repository

Default update repository in the app:

```text
imdipper19-stack/BAG1BAG1-Sims4ModOptimizer
```

You can change it in Settings -> GitHub Releases.

## How The App Checks Updates

The app calls:

```text
https://api.github.com/repos/imdipper19-stack/BAG1BAG1-Sims4ModOptimizer/releases/latest
```

It compares the latest tag, for example `v0.2.0`, with the local app version from:

```text
s4mo.__version__
```

If a newer version exists, the app opens the release asset URL in the browser.

## Release Naming

Use semantic tags:

```text
v0.1.1
v0.1.1
v0.2.0
```

Attach at least:

```text
Sims4ModOptimizer-portable-v0.1.1.zip
checksums.sha256
```

Attach when available:

```text
Sims4ModOptimizerSetup.exe
```

## Prepare Release Files

```powershell
.\prepare_github_release.ps1
```

This builds the app, creates the portable zip, writes `checksums.sha256`, and creates release notes.
If Inno Setup is installed and `iscc` is available in `PATH`, it also builds `Sims4ModOptimizerSetup.exe`.

## Publish With GitHub CLI

Install GitHub CLI and authenticate:

```powershell
gh auth login
```

Then publish:

```powershell
.\publish_github_release.ps1
```

If the tag already exists, the script uploads assets with `--clobber` and updates the release notes.

## Manual Upload

If you do not use GitHub CLI:

1. Open GitHub -> Releases -> Draft a new release.
2. Tag: `vX.Y.Z`.
3. Title: `Sims 4 Mod Optimizer vX.Y.Z`.
4. Upload files from `dist/release`.
5. Publish.
