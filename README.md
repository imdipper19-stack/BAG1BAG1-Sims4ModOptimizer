# Sims 4 Mod Optimizer

Windows desktop tool for inspecting, optimizing, and safely managing a The Sims 4 `Mods` folder.

## Features

### Core scanning
- Auto-detects the standard Mods folder on first launch with onboarding.
- Scans `.package`, `.ts4script`, archives (`.zip`, `.rar`, `.7z`) and config files.
- SHA-256 hash cache - repeated scans skip unchanged files and are faster on large folders.
- Detects categories: Hair, Clothes, BuildBuy, Script Mods, UI, Overrides, Gameplay and more.
- Risk scoring: low / medium / high per file.
- Skips symlinks to avoid scanning files outside the Mods folder.

### Dashboard
- Live metrics for file count, folder size, duplicate groups, conflicts, script mods and suspicious files.
- Top heaviest categories with progress bars.
- Quick-action panel for all major operations.
- Scan progress bar with cancel button.

### Duplicates
- Exact duplicates by SHA-256 hash.
- Similar-name duplicates by copy and version patterns.
- Ignore individual groups without deleting them.
- Column sorting.

### Heavy Files
- Top heaviest files with filters: All / Package / Script / Archives / Disabled.
- Search by filename.
- Column sorting.
- Export to CSV.
- Add selected files to a profile.

### Safe Disable / Restore
- Files are moved to `Mods/_Disabled_By_S4MO/` and never deleted automatically.
- Full action log with rollback.
- Restore all disabled mods at once.
- Optional cache cleanup after disabling files.

### Profiles
- Create named profiles by category selection.
- Activate a profile; inactive categories move to quarantine.
- Delete profiles.
- Profiles store original paths and work with already-disabled files.

### 50/50 Search
- Splits active mods into groups for step-by-step testing.
- Session persists across app restarts.
- Can start from the crash-helper suspicious list.

### Crash Helper
- Reads `lastException.txt`, `lastUIException.txt`, `lastCrash.txt`, `mc_lastexception.html` and Better Exceptions reports.
- Parses stack traces and extracts mod filenames mentioned in the exception.
- Cross-references extracted names with installed mods.
- Detects common problem types such as UI, script, import, trait and CAS issues.

### Conflicts
- Detects multiple versions of the same `.ts4script`.
- Flags multiple files in UI / Overrides / Gameplay categories.
- Only active, non-disabled files are checked.
- Conflict count is shown on the dashboard.

### Cache Cleaner
- Removes `localthumbcache.package`, `avatarcache.package`, exception logs and `onlinethumbnailcache`.
- Default mode removes only `localthumbcache.package`.

### Backup
- Creates a ZIP archive with a manifest.
- Checks free disk space before starting.
- Verifies archive integrity after creation.
- Backup folder is always outside the Mods folder.

### Settings
- Mods path, Sims 4 path, language and theme.
- Path validation on save.
- Dark theme applies live without restart.
- GitHub Releases update check.

### Updates
- Checks GitHub Releases for newer versions.
- Opens the release asset or release page in the browser.
- No license key or activation is used. The product is free for all Sims players.

### Safety
- Single-instance lock prevents two copies running at the same time.
- Permission errors on file moves show user-friendly messages.
- All destructive actions require confirmation.
- Action log supports per-entry rollback.

## Run From Source

Requires Python 3.12+.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements.txt
python -m s4mo.app
```

## Build EXE

```powershell
.\build_exe.ps1
```

Output:

```text
dist\Sims 4 Mod Optimizer.exe
```

The script bundles the app icon, UI assets and data JSON files.

## Build Installer

The installer uses Inno Setup 6.

```powershell
.\build_installer.ps1
```

Output:

```text
dist\installer\Sims4ModOptimizerSetup.exe
```

If Inno Setup is not installed yet, install it from https://jrsoftware.org/isinfo.php and run the script again.

## Build Portable ZIP

This creates a clean portable package with the `.exe` and README:

```powershell
.\build_portable_release.ps1
```

Output:

```text
dist\release\Sims4ModOptimizer-portable-vX.Y.Z.zip
```

## Prepare GitHub Release

```powershell
.\prepare_github_release.ps1
```

This creates:

```text
dist\release\Sims4ModOptimizer-portable-vX.Y.Z.zip
dist\release\checksums.sha256
dist\release\release-notes-vX.Y.Z.md
```

To publish with GitHub CLI:

```powershell
.\publish_github_release.ps1
```

More details: `docs/GITHUB_RELEASES.md`.

## Code Signing

Signing is supported through `sign_release.ps1`, but requires a real code signing certificate.

```powershell
.\sign_release.ps1
```

More details: `docs/CODE_SIGNING.md`.

## Privacy And Support

The app works locally and does not upload the user's Mods list, file hashes, crash logs, or personal paths.

- Privacy: `docs/PRIVACY.md`
- Support: `docs/SUPPORT.md`

## Localization

The UI supports `ru` and `en`. Change language in Settings and restart the app for a complete refresh.

More details: `docs/LOCALIZATION.md`.

## Data Folder

`s4mo/data/` contains JSON rule files used by the category detector and risk scorer:

- `categories.json` - keyword rules per category
- `risk_keywords.json` - high/medium risk keyword lists
- `rules.json` - scan settings, cache file names and backup options

## Safety Rules

The app never deletes mods automatically. Disable actions move files into:

```text
Mods/_Disabled_By_S4MO/
```

Mass operations are paired with an optional backup. The app shows possible problems and cannot guarantee that a mod is broken.

## Author

[@BAG1BAG1](https://t.me/BAG1BAG1)
