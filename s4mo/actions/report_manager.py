from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from s4mo.config import APP_DIR
from s4mo.models import ScanResult
from s4mo.utils import format_datetime, format_size, unique_destination


def save_basic_report(result: ScanResult, output_dir: Path | None = None) -> Path:
    if output_dir is None:
        output_dir = APP_DIR / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)
    path = unique_destination(output_dir / f"s4mo_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    temp_path = path.with_name(f"{path.name}.tmp")

    summary = result.summary
    lines = [
        "Sims 4 Mod Optimizer - Basic Report",
        f"Generated: {format_datetime(datetime.now())}",
        f"Mods folder: {result.mods_path}",
        "",
        "Summary",
        f"- Files: {summary.total_files}",
        f"- Total size: {format_size(summary.total_size_bytes)}",
        f"- Package files: {summary.package_files}",
        f"- Script mods: {summary.script_mods}",
        f"- Archives: {summary.archives}",
        f"- Disabled files: {summary.disabled_files}",
        f"- Suspicious files: {summary.suspicious_files}",
        f"- High risk files: {summary.high_risk_files}",
        f"- Duplicate groups: {len(result.duplicate_groups)}",
        "",
        "Top Categories",
    ]
    for category, size in list(result.category_sizes.items())[:12]:
        lines.append(f"- {category}: {format_size(size)}")

    lines.extend(["", "Top Heavy Files"])
    for file in sorted(result.files, key=lambda item: item.size_bytes, reverse=True)[:25]:
        lines.append(f"- {format_size(file.size_bytes)} | {file.category} | {file.relative_path}")

    lines.extend(["", "Duplicate Groups"])
    for group in result.duplicate_groups[:25]:
        lines.append(f"- {group.group_id} ({group.duplicate_type})")
        for file in group.files[:8]:
            lines.append(f"  - {file.relative_path}")

    try:
        temp_path.write_text("\n".join(lines), encoding="utf-8")
        temp_path.replace(path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    return path


def save_csv_report(result: ScanResult, output_dir: Path | None = None) -> Path:
    """Export scan results as a CSV file."""
    if output_dir is None:
        output_dir = APP_DIR / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)
    path = unique_destination(output_dir / f"s4mo_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    temp_path = path.with_name(f"{path.name}.tmp")

    try:
        with temp_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Файл", "Категория", "Размер (байт)", "Размер", "Риск", "Script", "Отключён", "Путь", "Изменён"])
            for file in sorted(result.files, key=lambda x: x.size_bytes, reverse=True):
                writer.writerow([
                    file.file_name,
                    file.category,
                    file.size_bytes,
                    format_size(file.size_bytes),
                    file.risk_level,
                    "да" if file.is_script else "нет",
                    "да" if file.is_disabled else "нет",
                    file.relative_path,
                    format_datetime(file.modified_at),
                ])
        temp_path.replace(path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    return path
