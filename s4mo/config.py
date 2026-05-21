from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


APP_DIR = Path.home() / ".s4mo"
SETTINGS_PATH = APP_DIR / "settings.json"
DATABASE_PATH = APP_DIR / "s4mo.sqlite3"


@dataclass
class AppConfig:
    mods_path: str = ""
    sims4_path: str = ""
    language: str = "ru"
    theme: str = "light"
    create_backup_before_actions: bool = True
    auto_clean_localthumbcache: bool = False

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
    known = {field.name for field in AppConfig.__dataclass_fields__.values()}
    return AppConfig(**{key: value for key, value in data.items() if key in known})


def save_config(config: AppConfig, path: Path = SETTINGS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(config), ensure_ascii=False, indent=2), encoding="utf-8")
