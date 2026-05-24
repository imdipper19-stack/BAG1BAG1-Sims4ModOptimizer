from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


APP_DIR = Path.home() / ".s4mo"
SETTINGS_PATH = APP_DIR / "settings.json"
DATABASE_PATH = APP_DIR / "s4mo.sqlite3"
DEFAULT_GITHUB_REPO = "imdipper19-stack/BAG1BAG1-Sims4ModOptimizer"
LEGACY_GITHUB_REPOS = {"BAG1BAG1/Sims4ModOptimizer"}


@dataclass
class AppConfig:
    mods_path: str = ""
    sims4_path: str = ""
    language: str = "ru"
    theme: str = "light"
    create_backup_before_actions: bool = True
    auto_clean_localthumbcache: bool = False
    github_repo: str = DEFAULT_GITHUB_REPO
    include_prerelease_updates: bool = False

    @property
    def mods_dir(self) -> Path | None:
        return Path(self.mods_path) if self.mods_path else None

    @property
    def sims4_dir(self) -> Path | None:
        if self.sims4_path:
            return Path(self.sims4_path)
        if self.mods_path:
            parent = Path(self.mods_path).parent
            return parent if parent.name.lower() == "the sims 4" else None
        return None


def load_config(path: Path = SETTINGS_PATH) -> AppConfig:
    if not path.exists():
        return AppConfig()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return AppConfig()
    if not isinstance(data, dict):
        return AppConfig()
    known = {field.name for field in AppConfig.__dataclass_fields__.values()}
    filtered = {key: value for key, value in data.items() if key in known}
    if filtered.get("github_repo") in LEGACY_GITHUB_REPOS:
        filtered["github_repo"] = DEFAULT_GITHUB_REPO
    return AppConfig(**filtered)


def save_config(config: AppConfig, path: Path = SETTINGS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(f"{path.name}.tmp")
    temp_path.write_text(json.dumps(asdict(config), ensure_ascii=False, indent=2), encoding="utf-8")
    temp_path.replace(path)
