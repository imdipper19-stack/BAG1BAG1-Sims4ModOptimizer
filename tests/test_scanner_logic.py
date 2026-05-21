from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from s4mo.actions.disable_file import disable_file
from s4mo.actions.file_state import restore_all_disabled, set_active_subset
from s4mo.actions.restore_file import restore_file
from s4mo.scanner.category_detector import detect_category, detect_risk_level
from s4mo.scanner.duplicate_finder import normalize_duplicate_name
from s4mo.scanner.mod_scanner import scan_mods_folder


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

            record = disable_file(mods, first)
            self.assertFalse(first.exists())
            self.assertTrue(record.new_path.exists())
            restore = restore_file(mods, record.new_path, record.original_path)
            self.assertTrue(restore.new_path.exists())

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


if __name__ == "__main__":
    unittest.main()
