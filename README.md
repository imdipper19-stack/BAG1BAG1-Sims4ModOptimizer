# Sims 4 Mod Optimizer

Windows desktop MVP for inspecting and safely managing a The Sims 4 `Mods` folder.

## Current MVP Scope

- Choose and save the Mods folder path.
- Scan `.package`, `.ts4script`, archives and common config/text files.
- Count files, folder size, script mods, archives and disabled files.
- Detect categories and risk levels from file names and folders.
- Find exact SHA-256 duplicates and similar-name duplicates.
- Show heavy files and heavy categories.
- Move files safely into `_Disabled_By_S4MO` instead of deleting them.
- Restore disabled files through the action log.
- Apply category profiles by safely moving inactive files into quarantine.
- Run a practical 50/50 flow and apply each active/inactive split to the Mods folder.
- Clean `localthumbcache.package` or temporary cache files.
- Read basic crash files such as `lastException.txt`, `lastUIException.txt`, and `lastCrash.txt`.
- Sidebar promo art and author link: [@BAG1BAG1](https://t.me/BAG1BAG1).

## Run

Use Python 3.12+.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements.txt
python -m s4mo.app
```

If Python 3.12 is not installed, install it first or adjust the `py -3.12` command to your local interpreter.

## Build EXE

```powershell
python -m pip install pyinstaller
pyinstaller --name "Sims 4 Mod Optimizer" --windowed --onefile --add-data "s4mo/assets/sidebar_sims_group.png;s4mo/assets" -m s4mo.app
```

## Safety Rules

The app does not delete mods automatically. Disable actions move files into:

```text
Mods/_Disabled_By_S4MO/
```

Mass operations should be paired with a backup. The app shows possible problems; it cannot guarantee that a mod is broken.
