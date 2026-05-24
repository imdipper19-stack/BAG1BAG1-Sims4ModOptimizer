from __future__ import annotations

import re
from pathlib import Path


LOW_RISK_CATEGORIES = {"Hair", "Clothes", "Shoes", "Makeup", "Skin", "BuildBuy", "Archives"}
MEDIUM_RISK_CATEGORIES = {"Traits", "Careers", "Gameplay", "Overrides"}
HIGH_RISK_CATEGORIES = {"Script Mods", "UI"}

CATEGORY_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    # High priority — checked first
    ("Script Mods", ("ts4script",)),
    ("UI", ("ui", "column", "columns", "menu", "interface", "cheats_extension", "hud", "panel")),
    ("Overrides", ("default", "override", "replacement", "slider", "preset", "replace")),
    ("Gameplay", ("gameplay", "aspiration", "overhaul", "tuning", "xml", "injector", "whim", "reward")),
    ("Traits", ("trait", "traits")),
    ("Careers", ("career", "careers", "job")),
    # Cosmetic — checked after gameplay/override
    ("Hair", ("hair", "hairstyle", "nightcrawler", "wingssims", "braid", "afro", "curly")),
    ("Clothes", ("clothes", "clothing", "dress", "top", "bottom", "shirt", "pants", "skirt", "jacket", "coat", "outfit")),
    ("Shoes", ("shoe", "shoes", "boots", "sneakers", "heel", "sandal", "slipper")),
    ("Makeup", ("makeup", "eyeliner", "lipstick", "blush", "eyeshadow", "contour", "highlighter", "mascara", "foundation")),
    ("Skin", ("skin", "overlay", "skinblend", "body", "freckle", "mole", "scar", "tattoo")),
    ("BuildBuy", ("build", "buy", "furniture", "decor", "chair", "table", "sofa", "kitchen", "bed", "lamp", "rug", "wall", "floor", "door", "window", "roof")),
)

HIGH_RISK_KEYWORDS = (
    "script",
    "core",
    "ui",
    "overhaul",
    "injector",
    "wicked",
    "basemental",
    "mccc",
    "mc_cmd_center",
)
MEDIUM_RISK_KEYWORDS = (
    "default",
    "override",
    "replacement",
    "slider",
    "preset",
    "trait",
    "career",
    "aspiration",
)


def _text_for_detection(path: Path, relative_path: str) -> str:
    return f"{relative_path} {path.name}".replace("\\", "/").lower()


def _matches_keyword(text: str, keyword: str) -> bool:
    if len(keyword) <= 3:
        # Short keywords need word-boundary matching to avoid false positives
        return bool(re.search(r'(?<![a-z0-9])' + re.escape(keyword) + r'(?![a-z0-9])', text))
    return keyword in text


def detect_category(path: Path, relative_path: str) -> str:
    extension = path.suffix.lower()
    if extension in {".zip", ".rar", ".7z"}:
        return "Archives"
    if extension == ".ts4script":
        return "Script Mods"

    text = _text_for_detection(path, relative_path)
    for category, keywords in CATEGORY_RULES:
        if any(_matches_keyword(text, keyword) for keyword in keywords):
            return category
    return "Unknown"


def detect_risk_level(path: Path, relative_path: str, category: str) -> str:
    text = _text_for_detection(path, relative_path)
    if path.suffix.lower() == ".ts4script" or category in HIGH_RISK_CATEGORIES:
        return "high"
    if any(keyword in text for keyword in HIGH_RISK_KEYWORDS):
        return "high"
    if category in MEDIUM_RISK_CATEGORIES or any(keyword in text for keyword in MEDIUM_RISK_KEYWORDS):
        return "medium"
    if category in LOW_RISK_CATEGORIES:
        return "low"
    return "medium"
