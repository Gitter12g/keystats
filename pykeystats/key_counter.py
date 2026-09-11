import ctypes
import ctypes.wintypes
import math
import sys
import winreg
from datetime import date, datetime

from PyQt6.QtCore import QObject, QElapsedTimer, QTimer, pyqtSignal, pyqtSlot

from day_stats import DayStats, TopKeyEntry
from key_names import key_name, find_vk_code_by_name, VK_LBUTTON, VK_RBUTTON, VK_MBUTTON
from windows_hooks import WindowsHooks
from xlsx_manager import XlsxManager


class KeyCounter(QObject):
    """Core logic: keyboard/mouse hooks, counting, timers, persistence."""

    # Signals matching original C++ Q_PROPERTY notifications
    recording_changed = pyqtSignal()
    keyboard_total_changed = pyqtSignal()
    mouse_left_changed = pyqtSignal()
    mouse_right_changed = pyqtSignal()
    mouse_middle_changed = pyqtSignal()
    mouse_total_changed = pyqtSignal()
    elapsed_changed = pyqtSignal()
    key_data_changed = pyqtSignal()
    mouse_freq_changed = pyqtSignal()
    always_on_top_changed = pyqtSignal()
    auto_startup_changed = pyqtSignal()
    save_success = pyqtSignal()
    save_failed = pyqtSignal(str)

    _instance = None

    def __init__(self, parent=None):
        super().__init__(parent)
        KeyCounter._instance = self

        # State
        self._recording = False
        self._key_counts: dict[int, int] = {}
        self._pressed_keys: set[int] = set()
        self._left_count = 0
        self._right_count = 0
        self._middle_count = 0
        self._total_keys = 0
        self._key_data: list[dict] = []
        self._always_on_top = False
        self._auto_startup = False
        self._current_date = date.today()
        self._paused_ms = 0
        self._key_name_cache: dict[int, str] = {}

        # Timers
        self._elapsed = QElapsedTimer()
        self._elapsed.start()

        self._midnight_timer = QTimer(self)
        self._midnight_timer.timeout.connect(self._check_midnight)
        self._midnight_timer.start(10000)

        # Debounce timer for refresh (200ms delay)
        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.timeout.connect(self._refresh_data)

        # Windows hooks
        self._hooks = WindowsHooks()

        # Excel manager
        self._xlsx = XlsxManager()

        # Load today's data from xlsx
        self._load_data()

        # Check auto startup from registry
        self._check_auto_startup()

    @staticmethod
    def instance():
        return KeyCounter._instance

    # --- Properties ---

    @property
    def recording(self) -> bool:
        return self._recording

    @property
    def keyboard_total_count(self) -> int:
        return self._total_keys

    @property
    def mouse_left_count(self) -> int:
        return self._left_count

    @property
    def mouse_right_count(self) -> int:
        return self._right_count

    @property
    def mouse_middle_count(self) -> int:
        return self._middle_count

    @property
    def mouse_total_count(self) -> int:
        return self._left_count + self._right_count + self._middle_count

    @property
    def elapsed_time_formatted(self) -> str:
        if self._recording:
            total_sec = self._elapsed.elapsed() // 1000
        else:
            total_sec = self._paused_ms // 1000
        h = total_sec // 3600
        m = (total_sec % 3600) // 60
        s = total_sec % 60
        return f"{h:02d}:{m:02d}:{s:02d}"

    @property
    def key_data(self) -> list[dict]:
        return self._key_data

    @property
    def mouse_left_freq(self) -> float:
        total = self._left_count + self._right_count + self._middle_count
        return 100.0 * self._left_count / total if total > 0 else 0.0

    @property
    def mouse_right_freq(self) -> float:
        total = self._left_count + self._right_count + self._middle_count
        return 100.0 * self._right_count / total if total > 0 else 0.0

    @property
    def mouse_middle_freq(self) -> float:
        total = self._left_count + self._right_count + self._middle_count
        return 100.0 * self._middle_count / total if total > 0 else 0.0

    @property
    def unique_keys(self) -> int:
        return len(self._key_counts)

    @property
    def always_on_top(self) -> bool:
        return self._always_on_top

    @property
    def auto_startup(self) -> bool:
        return self._auto_startup

    # --- Slots ---

    @pyqtSlot()
    def start_recording(self):
        if self._recording:
            return
        self._recording = True
        self._elapsed.restart()
        self._hooks.install(self._on_key_event, self._on_mouse_event)
        self.recording_changed.emit()

    @pyqtSlot()
    def stop_recording(self):
        if not self._recording:
            return
        self._recording = False
        self._paused_ms = self._elapsed.elapsed()
        self._hooks.uninstall()
        self._debounce_timer.stop()
        self._refresh_data()
        self.recording_changed.emit()

    @pyqtSlot()
    def clear_data(self):
        self._key_counts.clear()
        self._pressed_keys.clear()
        self._left_count = 0
        self._right_count = 0
        self._middle_count = 0
        self._total_keys = 0
        self._paused_ms = 0
        if self._recording:
            self._elapsed.restart()
        self._refresh_data()
        self.keyboard_total_changed.emit()
        self.mouse_left_changed.emit()
        self.mouse_right_changed.emit()
        self.mouse_middle_changed.emit()
        self.mouse_total_changed.emit()
        self.elapsed_changed.emit()
        self.mouse_freq_changed.emit()

    @pyqtSlot()
    def save_data(self) -> bool:
        stats = self._build_day_stats()
        if self._xlsx.save_day(stats):
            self.save_success.emit()
            return True
        self.save_failed.emit("Failed to save file")
        return False

    def set_always_on_top(self, on: bool):
        if self._always_on_top == on:
            return
        self._always_on_top = on
        self.always_on_top_changed.emit()
        # Find main window widget (QWidget, not QWindow)
        from PyQt6.QtWidgets import QApplication
        hwnd = 0
        for w in QApplication.topLevelWidgets():
            if w.isVisible() and w.windowTitle():
                hwnd = int(w.winId())
                break
        if hwnd:
            from windows_hooks import _user32
            HWND_TOPMOST = -1
            HWND_NOTOPMOST = -2
            SWP_NOMOVE = 0x0002
            SWP_NOSIZE = 0x0001
            SWP_NOACTIVATE = 0x0010
            _user32.SetWindowPos(
                hwnd,
                HWND_TOPMOST if on else HWND_NOTOPMOST,
                0, 0, 0, 0,
                SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
            )

    def set_auto_startup(self, on: bool):
        if self._auto_startup == on:
            return
        self._auto_startup = on
        self.auto_startup_changed.emit()
        self._apply_startup_setting()

    # --- Hook callbacks ---

    def _on_key_event(self, vk_code: int, is_down: bool):
        if is_down:
            self._on_key_down(vk_code)
        else:
            self._on_key_up(vk_code)

    def _on_mouse_event(self, button: int):
        if button == VK_LBUTTON:
            self._left_count += 1
            self.mouse_left_changed.emit()
            self.mouse_total_changed.emit()
        elif button == VK_RBUTTON:
            self._right_count += 1
            self.mouse_right_changed.emit()
            self.mouse_total_changed.emit()
        elif button == VK_MBUTTON:
            self._middle_count += 1
            self.mouse_middle_changed.emit()
            self.mouse_total_changed.emit()
        # Trigger debounced refresh for mouse events
        self._schedule_refresh()

    def _on_key_down(self, vk_code: int):
        if vk_code in self._pressed_keys:
            return
        self._pressed_keys.add(vk_code)
        self._key_counts[vk_code] = self._key_counts.get(vk_code, 0) + 1
        self._total_keys += 1
        self.keyboard_total_changed.emit()
        # Trigger debounced refresh for key events
        self._schedule_refresh()

    def _on_key_up(self, vk_code: int):
        self._pressed_keys.discard(vk_code)

    # --- Internal methods ---

    def _schedule_refresh(self):
        """Schedule a debounced refresh to avoid excessive updates."""
        self._debounce_timer.start(200)  # 200ms debounce delay

    def _refresh_data(self):
        self.elapsed_changed.emit()
        self.mouse_freq_changed.emit()

        # Sort key counts by count descending
        entries = sorted(self._key_counts.items(), key=lambda x: x[1], reverse=True)

        self._key_data.clear()
        for vk_code, count in entries:
            # Use cached key name
            if vk_code not in self._key_name_cache:
                self._key_name_cache[vk_code] = key_name(vk_code)
            
            self._key_data.append({
                "name": self._key_name_cache[vk_code],
                "count": count,
                "frequency": 100.0 * count / self._total_keys if self._total_keys > 0 else 0.0,
            })
        self.key_data_changed.emit()

    def _build_day_stats(self) -> DayStats:
        stats = DayStats()
        stats.dateTime = datetime.now()
        stats.keyTotal = self._total_keys
        stats.keys = len(self._key_counts)

        # Top 10 keys
        entries = sorted(self._key_counts.items(), key=lambda x: x[1], reverse=True)
        for vk_code, count in entries[:10]:
            # Use cached key name
            if vk_code not in self._key_name_cache:
                self._key_name_cache[vk_code] = key_name(vk_code)
            
            entry = TopKeyEntry()
            entry.name = self._key_name_cache[vk_code]
            entry.count = count
            entry.freq = round(100.0 * count / self._total_keys, 1) if self._total_keys > 0 else 0.0
            stats.topKeys.append(entry)

        mouse_total = self._left_count + self._right_count + self._middle_count
        stats.mouseTotal = mouse_total
        stats.lCnt = self._left_count
        stats.lFreq = round(100.0 * self._left_count / mouse_total, 1) if mouse_total > 0 else 0.0
        stats.rCnt = self._right_count
        stats.rFreq = round(100.0 * self._right_count / mouse_total, 1) if mouse_total > 0 else 0.0
        stats.mCnt = self._middle_count
        stats.mFreq = round(100.0 * self._middle_count / mouse_total, 1) if mouse_total > 0 else 0.0

        return stats

    def _load_data(self):
        loaded = self._xlsx.load_recent_days(1)
        today = date.today()

        for s in loaded:
            if s.date() == today:
                self._total_keys = s.keyTotal
                self._left_count = s.lCnt
                self._right_count = s.rCnt
                self._middle_count = s.mCnt
                for tk in s.topKeys:
                    vk = find_vk_code_by_name(tk.name)
                    if vk > 0:
                        self._key_counts[vk] = tk.count
                break

        self._refresh_data()
        self.keyboard_total_changed.emit()
        self.mouse_left_changed.emit()
        self.mouse_right_changed.emit()
        self.mouse_middle_changed.emit()
        self.mouse_total_changed.emit()
        self.mouse_freq_changed.emit()

    def _check_midnight(self):
        today = date.today()
        if today == self._current_date:
            return

        # Save yesterday's data
        stats = self._build_day_stats()
        stats.dateTime = datetime(self._current_date.year, self._current_date.month,
                                  self._current_date.day, 23, 59, 59)
        self._xlsx.save_day(stats)

        # Reset counters
        self._key_counts.clear()
        self._pressed_keys.clear()
        self._left_count = 0
        self._right_count = 0
        self._middle_count = 0
        self._total_keys = 0
        self._current_date = today

        self._refresh_data()
        self.keyboard_total_changed.emit()
        self.mouse_left_changed.emit()
        self.mouse_right_changed.emit()
        self.mouse_middle_changed.emit()
        self.mouse_total_changed.emit()
        self.elapsed_changed.emit()
        self.mouse_freq_changed.emit()

    def _check_auto_startup(self):
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_READ
            )
            app_name = self._get_app_name()
            try:
                winreg.QueryValueEx(key, app_name)
                self._auto_startup = True
            except FileNotFoundError:
                self._auto_startup = False
            winreg.CloseKey(key)
        except OSError:
            self._auto_startup = False

    def _apply_startup_setting(self):
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            app_name = self._get_app_name()
            if self._auto_startup:
                import os
                script_path = os.path.abspath(sys.argv[0])
                script_path = script_path.replace("/", "\\")
                if getattr(sys, 'frozen', False):
                    # Frozen exe: just use the exe path
                    cmd = f'"{sys.executable}"'
                else:
                    # Script mode: use python interpreter + script
                    python_path = sys.executable.replace("/", "\\")
                    cmd = f'"{python_path}" "{script_path}"'
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, app_name)
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
        except OSError:
            pass

    @staticmethod
    def _get_app_name() -> str:
        from PyQt6.QtCore import QCoreApplication
        name = QCoreApplication.applicationName()
        return name if name else "appkeystats"
