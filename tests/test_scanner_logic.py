from __future__ import annotations

import os
import tempfile
import unittest
import zipfile
from pathlib import Path

from s4mo.actions.backup_manager import create_backup
from s4mo.actions.cache_cleaner import clean_cache
from s4mo.actions.disable_file import disable_file
from s4mo.actions.file_state import disabled_path_for, restore_all_disabled, set_active_subset
from s4mo.actions.fifty_fifty_state import (
    SavedFiftyFiftyState,
    clear_fifty_fifty_state,
    load_fifty_fifty_state,
    save_fifty_fifty_state,
)
from s4mo.actions.report_manager import save_basic_report
from s4mo.actions.restore_file import restore_file
from s4mo.config import AppConfig, load_config, save_config
from s4mo.scanner.category_detector import detect_category, detect_risk_level
from s4mo.scanner.duplicate_finder import normalize_duplicate_name
from s4mo.scanner.mod_scanner import ScanCancelled, scan_mods_folder


class ScannerLogicTests(unittest.TestCase):
    def test_category_and_risk_detection(self) -> None:
        path = Path("Mods/UI/UI_Cheats_Extension.ts4script")
        category = detect_category(path, path.as_posix())
        self.assertEqual(category, "Script Mods")
        self.assertEqual(detect_risk_level(path, path.as_posix(), category), "high")

        hair = Path("Mods/Hair/nice_hair.package")
        category = detect_category(hair, hair.as_posix())
        self.assertEqual(category, "Hair")
        self.assertEqual(detect_risk_level(hair, hair.as_posix(), category), "low")

    def test_name_normalization(self) -> None:
        self.assertEqual(normalize_duplicate_name("hair (1).package"), "hair")
        self.assertEqual(normalize_duplicate_name("UI_Cheats_Extension_v2.ts4script"), "ui cheats extension")
        self.assertEqual(normalize_duplicate_name("buildbuy_set_old.package"), "buildbuy set")

    def test_scan_duplicates_and_safe_disable_restore(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            hair = mods / "Hair"
            hair.mkdir(parents=True)
            first = hair / "hair.package"
            second = hair / "hair (1).package"
            script = mods / "Scripts" / "UI_Cheats_Extension.ts4script"
            script.parent.mkdir()
            first.write_bytes(b"same-content")
            second.write_bytes(b"same-content")
            script.write_bytes(b"script")

            result = scan_mods_folder(mods, compute_hashes=True)
            self.assertEqual(result.summary.total_files, 3)
            self.assertEqual(result.summary.package_files, 2)
            self.assertEqual(result.summary.script_mods, 1)
            self.assertGreaterEqual(len(result.exact_duplicate_groups), 1)
            hashes = {file.file_name: file.hash_sha256 for file in result.files}
            self.assertIsNone(hashes["UI_Cheats_Extension.ts4script"])
            self.assertIsNotNone(hashes["hair.package"])

            record = disable_file(mods, first)
            self.assertFalse(first.exists())
            self.assertTrue(record.new_path.exists())
            restore = restore_file(mods, record.new_path, record.original_path)
            self.assertTrue(restore.new_path.exists())

            report = save_basic_report(result, Path(temp_dir) / "reports")
            self.assertTrue(report.exists())
            self.assertIn("Sims 4 Mod Optimizer", report.read_text(encoding="utf-8"))

    def test_scan_progress_callback(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            mods.mkdir()
            (mods / "a.package").write_bytes(b"a")
            events: list[tuple[int, int, str]] = []

            result = scan_mods_folder(
                mods,
                compute_hashes=True,
                progress_callback=lambda current, total, message: events.append((current, total, message)),
            )

            self.assertEqual(result.summary.total_files, 1)
            self.assertTrue(events)
            self.assertTrue(any("Сканирование" in message for _current, _total, message in events))

    def test_scan_can_be_cancelled(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            mods.mkdir()
            (mods / "a.package").write_bytes(b"a")
            with self.assertRaises(ScanCancelled):
                scan_mods_folder(mods, cancel_callback=lambda: True)

    def test_set_active_subset_and_restore_all(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            mods.mkdir()
            keep = mods / "keep.package"
            disable = mods / "disable.package"
            keep.write_bytes(b"keep")
            disable.write_bytes(b"disable")

            records = set_active_subset(mods, {keep}, {keep, disable})
            self.assertEqual(len(records), 1)
            self.assertTrue(keep.exists())
            self.assertFalse(disable.exists())
            self.assertTrue((mods / "_Disabled_By_S4MO" / "disable.package").exists())

            restored = restore_all_disabled(mods)
            self.assertEqual(len(restored), 1)
            self.assertTrue(disable.exists())

    def test_file_actions_reject_paths_outside_mods(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            mods = root / "Mods"
            mods.mkdir()
            outside = root / "outside.package"
            outside.write_bytes(b"outside")
            inside = mods / "inside.package"
            inside.write_bytes(b"inside")

            with self.assertRaises(ValueError):
                disable_file(mods, outside)
            with self.assertRaises(ValueError):
                disabled_path_for(mods, outside)
            with self.assertRaises(ValueError):
                set_active_subset(mods, {inside}, {inside, outside})

    def test_restore_rejects_quarantine_destination(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            mods.mkdir()
            original = mods / "a.package"
            original.write_bytes(b"a")
            record = disable_file(mods, original)

            with self.assertRaises(ValueError):
                restore_file(mods, record.new_path, mods / "_Disabled_By_S4MO" / "bad.package")

            self.assertTrue(record.new_path.exists())

    def test_backup_validates_selected_files_and_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            mods = root / "Mods"
            backup_dir = root / "Backups"
            mods.mkdir()
            file_path = mods / "Hair" / "a.package"
            file_path.parent.mkdir()
            file_path.write_bytes(b"a")
            outside = root / "outside.package"
            outside.write_bytes(b"outside")

            with self.assertRaises(ValueError):
                create_backup(mods, backup_dir=mods / "Backups")
            with self.assertRaises(ValueError):
                create_backup(mods, backup_dir=backup_dir, selected_files=[outside])
            with self.assertRaises(FileNotFoundError):
                create_backup(mods, backup_dir=backup_dir, selected_files=[mods / "missing.package"])

            archive = create_backup(mods, backup_dir=backup_dir, selected_files=[file_path])
            self.assertTrue(archive.exists())
            self.assertFalse((backup_dir / f"{archive.name}.tmp").exists())
            with zipfile.ZipFile(archive) as zip_file:
                names = set(zip_file.namelist())
                self.assertIn("Hair/a.package", names)
                self.assertIn("S4MO_BACKUP_MANIFEST.json", names)

    def test_fifty_fifty_state_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "state.json"
            state = SavedFiftyFiftyState(
                mods_path="C:/Mods",
                candidates=["a.package", "b.package"],
                step=2,
                max_steps=5,
            )
            save_fifty_fifty_state(state, path)
            loaded = load_fifty_fifty_state(path)
            self.assertEqual(loaded, state)
            self.assertFalse(path.with_name(f"{path.name}.tmp").exists())

            path.write_text("[1, 2, 3]", encoding="utf-8")
            self.assertIsNone(load_fifty_fifty_state(path))
            clear_fifty_fifty_state(path)
            self.assertFalse(path.exists())

    def test_config_rejects_invalid_json_shape_and_saves_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "settings.json"
            path.write_text("[1, 2, 3]", encoding="utf-8")
            self.assertEqual(load_config(path), AppConfig())

            config = AppConfig(mods_path="C:/Mods", sims4_path="C:/The Sims 4", theme="dark")
            save_config(config, path)
            self.assertEqual(load_config(path).mods_path, "C:/Mods")
            self.assertFalse(path.with_name(f"{path.name}.tmp").exists())

    def test_config_migrates_legacy_update_repository(self) -> None:
        from s4mo.config import DEFAULT_GITHUB_REPO

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "settings.json"
            path.write_text('{"github_repo": "BAG1BAG1/Sims4ModOptimizer"}', encoding="utf-8")

            self.assertEqual(load_config(path).github_repo, DEFAULT_GITHUB_REPO)

    def test_single_instance_lock_rejects_running_pid_and_reuses_stale_lock(self) -> None:
        from s4mo.single_instance import SingleInstanceLock

        with tempfile.TemporaryDirectory() as temp_dir:
            lock_path = Path(temp_dir) / "s4mo.lock"
            lock_path.write_text(str(os.getpid()), encoding="utf-8")
            self.assertFalse(SingleInstanceLock(lock_path).acquire())

            lock_path.write_text("99999999", encoding="utf-8")
            lock = SingleInstanceLock(lock_path)
            self.assertTrue(lock.acquire())
            self.assertEqual(lock_path.read_text(encoding="utf-8"), str(os.getpid()))
            lock.release()
            self.assertFalse(lock_path.exists())

    def test_report_uses_unique_names_and_no_temp_leftovers(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            mods.mkdir()
            (mods / "a.package").write_bytes(b"a")
            result = scan_mods_folder(mods, compute_hashes=False)
            report_dir = Path(temp_dir) / "reports"

            first = save_basic_report(result, report_dir)
            second = save_basic_report(result, report_dir)
            self.assertNotEqual(first, second)
            self.assertFalse(list(report_dir.glob("*.tmp")))

    def test_cache_cleaner_removes_only_known_cache_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            sims = Path(temp_dir) / "The Sims 4"
            sims.mkdir()
            cache = sims / "localthumbcache.package"
            keep = sims / "important.package"
            cache.write_bytes(b"cache")
            keep.write_bytes(b"keep")

            removed = clean_cache(sims)
            self.assertEqual(removed, [cache])
            self.assertFalse(cache.exists())
            self.assertTrue(keep.exists())

    def test_database_prunes_hash_cache_for_empty_scan(self) -> None:
        from s4mo.database import Database

        with tempfile.TemporaryDirectory() as temp_dir:
            database = Database(Path(temp_dir) / "s4mo.sqlite3")
            database.update_hash_cache(
                [
                    ("C:/Mods/a.package", 1, "2026-05-22 10:00:00", "hash-a"),
                    ("C:/Mods/b.package", 2, "2026-05-22 10:00:00", "hash-b"),
                ]
            )
            database.prune_hash_cache({"C:/Mods/a.package"})
            self.assertEqual(len(database.all_hash_cache()), 1)

            database.prune_hash_cache(set())
            self.assertEqual(database.all_hash_cache(), {})

    def test_database_recovers_from_corrupted_sqlite_file(self) -> None:
        from s4mo.database import Database

        with tempfile.TemporaryDirectory() as temp_dir:
            database_path = Path(temp_dir) / "s4mo.sqlite3"
            database_path.write_bytes(b"this is not a sqlite database")

            database = Database(database_path)

            self.assertEqual(database.profiles(), [])
            recovered = list(Path(temp_dir).glob("s4mo.corrupt-*.sqlite3"))
            self.assertEqual(len(recovered), 1)
            self.assertEqual(recovered[0].read_bytes(), b"this is not a sqlite database")

    def test_crash_analyzer_matches_nested_mod_path_from_log(self) -> None:
        from datetime import datetime

        from s4mo.crash_helper.crash_analyzer import analyze_crash
        from s4mo.crash_helper.exception_reader import ExceptionFile
        from s4mo.models import ModFile

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            log = root / "lastException.txt"
            log.write_text(
                'Traceback: File "Mods/UI/UI_Cheats_Extension.ts4script", line 1, in <module>\n'
                "AttributeError: object has no attribute test",
                encoding="utf-8",
            )
            now = datetime.now()
            mod = ModFile(
                path=root / "Mods" / "UI" / "UI_Cheats_Extension.ts4script",
                relative_path="UI/UI_Cheats_Extension.ts4script",
                file_name="UI_Cheats_Extension.ts4script",
                extension=".ts4script",
                size_bytes=1,
                hash_sha256=None,
                category="Script Mods",
                risk_level="high",
                is_script=True,
                is_disabled=False,
                modified_at=now,
                scanned_at=now,
            )
            exception = ExceptionFile(log, log.name, log.stat().st_size, now)

            analysis = analyze_crash((exception,), (mod,))

            self.assertIn("ui_cheats_extension.ts4script", analysis.extracted_names)
            self.assertEqual(analysis.suspicious_mods[0], mod)

    def test_set_active_subset_handles_already_disabled_files(self) -> None:
        """set_active_subset must handle files that are already in _Disabled_By_S4MO."""
        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            mods.mkdir()
            keep = mods / "keep.package"
            keep.write_bytes(b"keep")

            # Pre-disable a file manually
            disabled_root = mods / "_Disabled_By_S4MO"
            disabled_root.mkdir()
            already_disabled = disabled_root / "already.package"
            already_disabled.write_bytes(b"already")

            # Calling set_active_subset with the disabled path in candidates
            # should not raise and should not try to disable it again
            records = set_active_subset(
                mods,
                {keep},
                {keep, already_disabled},
            )
            # already_disabled should stay disabled (no action needed)
            self.assertTrue(already_disabled.exists())
            self.assertTrue(keep.exists())
            # Only keep is in active set, already_disabled is not — but it's
            # already disabled so no move should happen
            self.assertEqual(len(records), 0)

    def test_set_active_subset_restores_disabled_file_when_needed(self) -> None:
        """set_active_subset must restore a disabled file when it should be active."""
        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            mods.mkdir()
            original = mods / "restore_me.package"
            original.write_bytes(b"data")

            # Disable it first
            from s4mo.actions.disable_file import disable_file
            record = disable_file(mods, original)
            self.assertFalse(original.exists())
            self.assertTrue(record.new_path.exists())

            # Now set_active_subset with original path in active set
            records = set_active_subset(mods, {original}, {original})
            self.assertEqual(len(records), 1)
            self.assertTrue(original.exists())

    def test_conflicts_exclude_disabled_files(self) -> None:
        """find_simple_conflicts must not flag disabled files."""
        import tempfile
        from s4mo.scanner.mod_scanner import scan_mods_folder
        from s4mo.ui.conflicts_page import find_simple_conflicts

        with tempfile.TemporaryDirectory() as temp_dir:
            mods = Path(temp_dir) / "Mods"
            scripts = mods / "Scripts"
            scripts.mkdir(parents=True)
            disabled = mods / "_Disabled_By_S4MO" / "Scripts"
            disabled.mkdir(parents=True)

            # Two versions of same script — one disabled
            (scripts / "UI_Cheats_v1.ts4script").write_bytes(b"v1")
            (disabled / "UI_Cheats_v2.ts4script").write_bytes(b"v2")

            result = scan_mods_folder(mods, compute_hashes=False)
            conflicts = find_simple_conflicts(result.files)
            # Should not flag a conflict since one version is disabled
            script_conflicts = [c for c in conflicts if c[0] == "Script"]
            self.assertEqual(len(script_conflicts), 0)

    def test_suspicious_reason_no_unknown_category(self) -> None:
        """Unknown category should not produce a suspicious_reason."""
        from s4mo.scanner.mod_scanner import _suspicious_reason
        path = Path("Mods/SomeFolder/random_file.package")
        reason = _suspicious_reason(path, "Unknown", "medium")
        self.assertIsNone(reason)

    def test_suspicious_reason_archive(self) -> None:
        """Archive files should always produce a suspicious_reason."""
        from s4mo.scanner.mod_scanner import _suspicious_reason
        path = Path("Mods/Hair/hair_pack.zip")
        reason = _suspicious_reason(path, "Archives", "low")
        self.assertIsNotNone(reason)
        self.assertIn("Архив", reason)

    def test_github_release_update_parsing(self) -> None:
        from s4mo.updater import compare_versions, parse_github_release, select_update_asset

        payload = {
            "tag_name": "v0.2.0",
            "name": "Sims 4 Mod Optimizer v0.2.0",
            "html_url": "https://github.com/imdipper19-stack/BAG1BAG1-Sims4ModOptimizer/releases/tag/v0.2.0",
            "body": "Release notes",
            "assets": [
                {
                    "name": "checksums.sha256",
                    "browser_download_url": "https://example.com/checksums.sha256",
                    "size": 64,
                },
                {
                    "name": "Sims4ModOptimizerSetup.exe",
                    "browser_download_url": "https://example.com/Sims4ModOptimizerSetup.exe",
                    "size": 100,
                },
            ],
        }
        update = parse_github_release(payload, current_version="0.1.0")
        self.assertTrue(update.is_newer)
        self.assertEqual(update.latest_version, "0.2.0")
        self.assertEqual(update.asset.name, "Sims4ModOptimizerSetup.exe")
        self.assertGreater(compare_versions("0.2.0", "0.1.9"), 0)
        self.assertEqual(compare_versions("v1.0.0", "1.0"), 0)
        self.assertIsNone(select_update_asset([]))

    def test_crash_recommendations_explain_missing_exact_mod_name(self) -> None:
        from s4mo.crash_helper.crash_analyzer import CrashAnalysis
        from s4mo.crash_helper.recommendation_engine import build_recommendations

        analysis = CrashAnalysis(
            problem_type="Возможная ошибка script-мода или UI-мода.",
            attention_order=("UI-моды", "Script-моды"),
            suspicious_mods=tuple(),
            recommendation="Временно отключите подозрительные файлы и запустите игру снова.",
            extracted_names=tuple(),
        )

        text = "\n".join(build_recommendations(analysis))
        self.assertIn("Файл ошибки не содержит точное имя", text)
        self.assertIn("50/50", text)


if __name__ == "__main__":
    unittest.main()
