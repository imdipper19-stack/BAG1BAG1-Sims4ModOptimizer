from __future__ import annotations

from pathlib import Path


LOW_RISK_CATEGORIES = {"Hair", "Clothes", "Shoes", "Makeup", "Skin", "BuildBuy", "Archives"}
MEDIUM_RISK_CATEGORIES = {"Traits", "Careers", "Gameplay", "Overrides"}
HIGH_RISK_CATEGORIES = {"Script Mods", "UI"}

CATEGORY_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Script Mods", ("ts4script",)),
    ("UI", ("ui", "column", "columns", "menu", "interface", "cheats_extension")),
    ("Traits", ("trait", "traits")),
    ("Careers", ("career", "careers")),
    ("Gameplay", ("gameplay", "aspiration", "overhaul", "tuning", "xml", "injector")),
    ("Overrides", ("default", "override", "replacement", "slider", "preset")),
    ("Hair", ("hair", "hairstyle", "nightcrawler", "wingssims")),
    ("Clothes", ("clothes", "clothing", "dress", "top", "bottom", "shirt", "pants", "skirt")),
    ("Shoes", ("shoe", "shoes", "boots", "sneakers", "heel")),
    ("Makeup", ("makeup", "eyeliner", "lipstick", "blush", "eyeshadow")),
    ("Skin", ("skin", "overlay", "skinblend", "body")),
    ("BuildBuy", ("build", "buy", "furniture", "decor", "chair", "table", "sofa", "kitchen")),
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


def detect_category(path: Path, relative_path: str) -> str:
    extension = path.suffix.lower()
    if extension in {".zip", ".rar", ".7z"}:
        return "Archives"
    if extension == ".ts4script":
        return "Script Mods"

    text = _text_for_detection(path, relative_path)
    for category, keywords in CATEGORY_RULES:
        if any(keyword in text for keyword in keywords):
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
