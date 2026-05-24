from __future__ import annotations

import ctypes
import os
import sys
from pathlib import Path

from s4mo.config import APP_DIR


LOCK_PATH = APP_DIR / "s4mo.lock"


class SingleInstanceLock:
    """Prevents multiple instances of the application from running simultaneously."""

    def __init__(self, path: Path = LOCK_PATH) -> None:
        self.path = path
        self._lock_file = None

    def acquire(self) -> bool:
        """Try to acquire the lock. Returns True if successful, False if another instance is running."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            # Write our PID to the lock file
            if self.path.exists():
                # Check if the PID in the file is still running
                try:
                    pid = int(self.path.read_text(encoding="utf-8").strip())
                    if _is_process_running(pid):
                        return False
                except (ValueError, OSError):
                    pass  # Stale lock file — proceed to overwrite
            self.path.write_text(str(os.getpid()), encoding="utf-8")
            return True
        except OSError:
            return True  # If we can't create the lock, allow running (fail open)

    def release(self) -> None:
        """Release the lock."""
        try:
            if self.path.exists():
                pid_text = self.path.read_text(encoding="utf-8").strip()
                if pid_text == str(os.getpid()):
                    self.path.unlink()
        except OSError:
            pass


def _is_process_running(pid: int) -> bool:
    """Check if a process with the given PID is running."""
    if pid <= 0:
        return False
    if sys.platform == "win32":
        return _is_windows_process_running(pid)
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def _is_windows_process_running(pid: int) -> bool:
    process_query_limited_information = 0x1000
    still_active = 259
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.OpenProcess(process_query_limited_information, False, int(pid))
    if not handle:
        return False
    try:
        exit_code = ctypes.c_ulong()
        if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
            return False
        return exit_code.value == still_active
    finally:
        kernel32.CloseHandle(handle)
