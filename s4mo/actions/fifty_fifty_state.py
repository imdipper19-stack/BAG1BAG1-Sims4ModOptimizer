from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from s4mo.config import APP_DIR


STATE_PATH = APP_DIR / "fifty_fifty_state.json"


@dataclass(frozen=True)
class SavedFiftyFiftyState:
    mods_path: str
    candidates: list[str]
    step: int
    max_steps: int


def save_fifty_fifty_state(state: SavedFiftyFiftyState, path: Path = STATE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(f"{path.name}.tmp")
    temp_path.write_text(json.dumps(asdict(state), ensure_ascii=False, indent=2), encoding="utf-8")
    temp_path.replace(path)


def load_fifty_fifty_state(path: Path = STATE_PATH) -> SavedFiftyFiftyState | None:
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return None
        return SavedFiftyFiftyState(
            mods_path=str(data["mods_path"]),
            candidates=list(data["candidates"]),
            step=int(data["step"]),
            max_steps=int(data["max_steps"]),
        )
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        return None


def clear_fifty_fifty_state(path: Path = STATE_PATH) -> None:
    try:
        path.unlink()
    except (FileNotFoundError, OSError):
        return
