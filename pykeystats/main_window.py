from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFrame,
    QLabel, QPushButton, QListWidget, QListWidgetItem,
    QSizePolicy, QApplication,
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QFont, QColor, QPainter, QBrush, QPen

from key_counter import KeyCounter
from settings_dialog import SettingsDialog


class FreqBarWidget(QWidget):
    """Custom widget that draws a frequency bar."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._ratio = 0.0
        self.setMinimumHeight(4)
        self.setMaximumWidth(60)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_ratio(self, ratio: float):
        self._ratio = max(0.0, min(1.0, ratio))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        h = self.height()
        r = 2

        # Background
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#1a1a1a")))
        painter.drawRoundedRect(0, 0, w, h, r, r)

        # Fill bar
        fill_w = int(w * self._ratio)
        if fill_w > 0:
            painter.setBrush(QBrush(QColor("#ff8c00")))
            painter.drawRoundedRect(0, 0, fill_w, h, r, r)

        painter.end()


class KeyListItem(QWidget):
    """Custom widget for a single key entry in the list."""

    def __init__(self, name: str, count: int, frequency: float, ratio: float,
                 bg_color: str, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color: {bg_color};")
        self.setFixedHeight(26)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 0)
        layout.setSpacing(0)

        # Key name label (orange tag)
        name_label = QLabel(name)
        name_label.setFixedSize(50, 20)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setStyleSheet(
            "background-color: #141414; color: #ff8c00; "
            "font-size: 12px; font-weight: bold; border-radius: 3px;"
        )
        layout.addWidget(name_label)
        layout.addSpacing(4)

        # Count label
        count_label = QLabel(str(count))
        count_label.setFixedWidth(50)
        count_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        count_label.setStyleSheet(
            "color: #e0e0e0; font-size: 14px; font-weight: bold; "
            "font-family: Consolas; background-color: transparent;"
        )
        layout.addWidget(count_label)

        # Separator
        sep = QFrame()
        sep.setFixedWidth(3)
        sep.setStyleSheet("background-color: #1a1a1a;")
        layout.addWidget(sep)

        # Frequency bar
        self._freq_bar = FreqBarWidget()
        self._freq_bar.set_ratio(ratio)
        layout.addWidget(self._freq_bar)

        # Frequency percentage
        freq_label = QLabel(f"{frequency:.1f}")
        freq_label.setFixedWidth(52)
        freq_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        freq_label.setStyleSheet(
            "color: #909090; font-size: 14px; font-weight: bold; "
            "font-family: Consolas; background-color: transparent;"
        )
        layout.addWidget(freq_label)


class MainWindow(QMainWindow):
    """Main application window with dark theme."""

    def __init__(self, counter: KeyCounter, parent=None):
        super().__init__(parent)
        self._counter = counter
        self._settings_dialog = None

        self.setWindowTitle("Key & Mouse Stat")
        self.resize(390, 650)
        self.setMinimumSize(390, 500)
        self.setStyleSheet("QMainWindow { background-color: #000000; }")

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(6, 6, 6, 6)
        main_layout.setSpacing(4)

        # --- Top control area ---
        top_frame = self._create_top_area()
        main_layout.addWidget(top_frame)

        # --- Keyboard area ---
        kb_frame = self._create_keyboard_area()
        main_layout.addWidget(kb_frame, stretch=1)

        # --- Mouse area ---
        ms_frame = self._create_mouse_area()
        main_layout.addWidget(ms_frame)

        # --- Save popup label (hidden initially) ---
        self._save_popup = QLabel(self)
        self._save_popup.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._save_popup.setStyleSheet(
            "background-color: #33aa44; color: #000000; "
            "font-size: 15px; font-weight: bold; border-radius: 6px;"
        )
        self._save_popup.setFixedHeight(36)
        self._save_popup.hide()
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(self._save_popup.hide)

        # Connect counter signals
        self._connect_signals()

    def _create_top_area(self) -> QFrame:
        frame = QFrame()
        frame.setFixedHeight(70)
        frame.setStyleSheet(
            "QFrame { background-color: #0a0a0a; border-radius: 6px; }"
        )
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(4)

        # Row 1: Title + indicator + timer
        row1 = QHBoxLayout()
        row1.setSpacing(8)

        title = QLabel("Key & Mouse Stat")
        title.setStyleSheet(
            "color: #e0e0e0; font-size: 16px; font-weight: bold; "
            "background-color: transparent;"
        )
        row1.addWidget(title)
        row1.addStretch()

        # REC/STOP indicator
        self._indicator = QLabel()
        self._indicator.setFixedSize(10, 10)
        self._update_indicator()
        row1.addWidget(self._indicator)

        self._status_label = QLabel("REC" if self._counter.recording else "STOP")
        self._status_label.setStyleSheet(
            f"color: {'#00ff66' if self._counter.recording else '#ff4444'}; "
            "font-size: 13px; font-weight: bold; background-color: transparent;"
        )
        row1.addWidget(self._status_label)

        self._timer_label = QLabel(self._counter.elapsed_time_formatted)
        self._timer_label.setStyleSheet(
            "color: #ff8c00; font-size: 16px; font-family: Consolas; "
            "background-color: transparent;"
        )
        row1.addWidget(self._timer_label)
        layout.addLayout(row1)

        # Row 2: Buttons
        row2 = QHBoxLayout()
        row2.setSpacing(8)
        row2.addStretch()

        # Start/Stop button
        self._start_btn = QPushButton(
            "Stop" if self._counter.recording else "Start"
        )
        self._start_btn.setFixedSize(64, 28)
        self._update_start_btn_style()
        self._start_btn.clicked.connect(self._toggle_recording)
        row2.addWidget(self._start_btn)

        # Clear button
        clear_btn = QPushButton("Clear")
        clear_btn.setFixedSize(56, 28)
        clear_btn.setStyleSheet(
            "QPushButton { background-color: #ff4444; color: #000000; "
            "font-size: 13px; font-weight: bold; border-radius: 4px; }"
            "QPushButton:hover { background-color: #cc3333; }"
        )
        clear_btn.clicked.connect(self._counter.clear_data)
        row2.addWidget(clear_btn)

        # Save button
        save_btn = QPushButton("Save")
        save_btn.setFixedSize(56, 28)
        save_btn.setStyleSheet(
            "QPushButton { background-color: #33aa44; color: #000000; "
            "font-size: 13px; font-weight: bold; border-radius: 4px; }"
            "QPushButton:hover { background-color: #228833; }"
        )
        save_btn.clicked.connect(self._counter.save_data)
        row2.addWidget(save_btn)

        # Settings button
        settings_btn = QPushButton("\u2699")
        settings_btn.setFixedSize(32, 28)
        settings_btn.setStyleSheet(
            "QPushButton { background-color: #222222; color: #e0e0e0; "
            "font-size: 15px; border-radius: 4px; }"
            "QPushButton:hover { background-color: #333333; }"
        )
        settings_btn.clicked.connect(self._open_settings)
        row2.addWidget(settings_btn)

        layout.addLayout(row2)
        return frame

    def _create_keyboard_area(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(
            "QFrame { background-color: #0a0a0a; border-radius: 6px; }"
        )
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)

        # Title row
        title_row = QHBoxLayout()
        title_row.setSpacing(6)

        kb_title = QLabel("Keyboard")
        kb_title.setStyleSheet(
            "color: #e0e0e0; font-size: 15px; font-weight: bold; "
            "background-color: transparent;"
        )
        title_row.addWidget(kb_title)
        title_row.addStretch()

        # Total badge
        self._kb_total_label = QLabel(f"Total: {self._counter.keyboard_total_count}")
        self._kb_total_label.setStyleSheet(
            "background-color: #141414; color: #ff8c00; "
            "font-size: 13px; font-weight: bold; border-radius: 4px; padding: 2px 6px;"
        )
        title_row.addWidget(self._kb_total_label)

        # Keys badge
        self._kb_keys_label = QLabel(f"Keys: {self._counter.unique_keys}")
        self._kb_keys_label.setStyleSheet(
            "background-color: #141414; color: #909090; "
            "font-size: 13px; font-weight: bold; border-radius: 4px; padding: 2px 6px;"
        )
        title_row.addWidget(self._kb_keys_label)
        layout.addLayout(title_row)

        # Header row
        header = QFrame()
        header.setFixedHeight(24)
        header.setStyleSheet("background-color: #141414; border-radius: 4px;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 0, 8, 0)

        for text, width in [("Key", 44), ("Cnt", 44)]:
            lbl = QLabel(text)
            lbl.setFixedWidth(width)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(
                "color: #909090; font-weight: bold; font-size: 13px; "
                "background-color: transparent;"
            )
            header_layout.addWidget(lbl)

        sep = QFrame()
        sep.setFixedWidth(3)
        sep.setStyleSheet("background-color: #1a1a1a;")
        header_layout.addWidget(sep)

        spacer = QWidget()
        spacer.setFixedWidth(60)
        spacer.setStyleSheet("background-color: transparent;")
        header_layout.addWidget(spacer)

        pct = QLabel("%")
        pct.setFixedWidth(50)
        pct.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pct.setStyleSheet(
            "color: #909090; font-weight: bold; font-size: 13px; "
            "background-color: transparent;"
        )
        header_layout.addWidget(pct)
        layout.addWidget(header)

        # Key list
        self._key_list = QListWidget()
        self._key_list.setStyleSheet(
            "QListWidget { background-color: transparent; border: none; }"
            "QListWidget::item { padding: 0; margin: 0; }"
            "QScrollBar:vertical { width: 6px; background: transparent; }"
            "QScrollBar::handle:vertical { background: #333333; border-radius: 3px; min-height: 20px; }"
            "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }"
        )
        self._key_list.setSpacing(1)
        layout.addWidget(self._key_list)

        return frame

    def _create_mouse_area(self) -> QFrame:
        frame = QFrame()
        frame.setMinimumHeight(120)
        frame.setMaximumHeight(140)
        frame.setStyleSheet(
            "QFrame { background-color: #0a0a0a; border-radius: 6px; }"
        )
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # Title
        ms_title = QLabel("Mouse")
        ms_title.setStyleSheet(
            "color: #e0e0e0; font-size: 15px; font-weight: bold; "
            "background-color: transparent;"
        )
        layout.addWidget(ms_title)

        # Mouse stats row
        row = QHBoxLayout()
        row.setSpacing(16)

        # Left click
        left_widget = self._create_mouse_group("L", "#ff8c00",
                                                self._counter.mouse_left_count,
                                                self._counter.mouse_left_freq,
                                                "#ff8c00")
        self._mouse_l_count = left_widget[1]
        self._mouse_l_freq = left_widget[2]
        row.addWidget(left_widget[0])

        # Middle click
        mid_widget = self._create_mouse_group("M", "#909090",
                                               self._counter.mouse_middle_count,
                                               self._counter.mouse_middle_freq,
                                               "#909090")
        self._mouse_m_count = mid_widget[1]
        self._mouse_m_freq = mid_widget[2]
        row.addWidget(mid_widget[0])

        # Right click
        right_widget = self._create_mouse_group("R", "#ff4444",
                                                 self._counter.mouse_right_count,
                                                 self._counter.mouse_right_freq,
                                                 "#ff4444")
        self._mouse_r_count = right_widget[1]
        self._mouse_r_freq = right_widget[2]
        row.addWidget(right_widget[0])

        row.addStretch()

        # Total
        total_widget = QWidget()
        total_widget.setStyleSheet("background-color: transparent;")
        total_layout = QVBoxLayout(total_widget)
        total_layout.setSpacing(0)
        total_label = QLabel("Total")
        total_label.setStyleSheet(
            "color: #909090; font-size: 12px; background-color: transparent;"
        )
        total_layout.addWidget(total_label)
        self._mouse_total_label = QLabel(str(self._counter.mouse_total_count))
        self._mouse_total_label.setStyleSheet(
            "color: #e0e0e0; font-size: 23px; font-weight: bold; "
            "font-family: Consolas; background-color: transparent;"
        )
        total_layout.addWidget(self._mouse_total_label)
        row.addWidget(total_widget)

        layout.addLayout(row)
        return frame

    def _create_mouse_group(self, letter: str, circle_color: str,
                            count: int, freq: float, freq_color: str):
        """Create a mouse button group (circle + count + freq). Returns (widget, count_label, freq_label)."""
        widget = QWidget()
        widget.setStyleSheet("background-color: transparent;")
        h_layout = QHBoxLayout(widget)
        h_layout.setSpacing(6)
        h_layout.setContentsMargins(0, 0, 0, 0)

        # Circle
        circle = QLabel(letter)
        circle.setFixedSize(28, 28)
        circle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        circle.setStyleSheet(
            f"background-color: {circle_color}; color: #000000; "
            "font-size: 14px; font-weight: bold; border-radius: 14px;"
        )
        h_layout.addWidget(circle)

        # Count + freq column
        v_widget = QWidget()
        v_widget.setStyleSheet("background-color: transparent;")
        v_layout = QVBoxLayout(v_widget)
        v_layout.setSpacing(0)
        v_layout.setContentsMargins(0, 0, 0, 0)

        count_label = QLabel(str(count))
        count_label.setStyleSheet(
            "color: #e0e0e0; font-size: 19px; font-weight: bold; "
            "font-family: Consolas; background-color: transparent;"
        )
        v_layout.addWidget(count_label)

        freq_label = QLabel(f"{freq:.1f}")
        freq_label.setStyleSheet(
            f"color: {freq_color}; font-size: 12px; background-color: transparent;"
        )
        v_layout.addWidget(freq_label)

        h_layout.addWidget(v_widget)
        return widget, count_label, freq_label

    def _connect_signals(self):
        c = self._counter
        c.recording_changed.connect(self._on_recording_changed)
        c.elapsed_changed.connect(self._on_elapsed_changed, Qt.ConnectionType.QueuedConnection)
        c.keyboard_total_changed.connect(self._on_keyboard_total_changed, Qt.ConnectionType.QueuedConnection)
        c.key_data_changed.connect(self._on_key_data_changed, Qt.ConnectionType.QueuedConnection)
        c.mouse_left_changed.connect(self._on_mouse_changed, Qt.ConnectionType.QueuedConnection)
        c.mouse_right_changed.connect(self._on_mouse_changed, Qt.ConnectionType.QueuedConnection)
        c.mouse_middle_changed.connect(self._on_mouse_changed, Qt.ConnectionType.QueuedConnection)
        c.mouse_total_changed.connect(self._on_mouse_changed, Qt.ConnectionType.QueuedConnection)
        c.mouse_freq_changed.connect(self._on_mouse_changed, Qt.ConnectionType.QueuedConnection)
        c.save_success.connect(lambda: self._show_save_popup("保存成功"))
        c.save_failed.connect(lambda reason: self._show_save_popup(f"保存失败: {reason}"))

    # --- Slot implementations ---

    def _on_recording_changed(self):
        self._update_indicator()
        self._update_start_btn_style()
        self._start_btn.setText("Stop" if self._counter.recording else "Start")
        self._status_label.setText("REC" if self._counter.recording else "STOP")
        color = "#00ff66" if self._counter.recording else "#ff4444"
        self._status_label.setStyleSheet(
            f"color: {color}; font-size: 13px; font-weight: bold; "
            "background-color: transparent;"
        )

    def _on_elapsed_changed(self):
        self._timer_label.setText(self._counter.elapsed_time_formatted)

    def _on_keyboard_total_changed(self):
        self._kb_total_label.setText(f"Total: {self._counter.keyboard_total_count}")
        self._kb_keys_label.setText(f"Keys: {self._counter.unique_keys}")

    def _on_key_data_changed(self):
        self._on_keyboard_total_changed()  # Also update total/keys
        self._key_list.clear()
        data = self._counter.key_data
        max_count = data[0]["count"] if data else 1
        for i, item in enumerate(data):
            bg = "#0a0a0a" if i % 2 == 0 else "#111111"
            ratio = item["count"] / max(max_count, 1)
            widget = KeyListItem(
                item["name"], item["count"], item["frequency"], ratio, bg
            )
            list_item = QListWidgetItem()
            list_item.setSizeHint(QSize(0, 26))
            self._key_list.addItem(list_item)
            self._key_list.setItemWidget(list_item, widget)

    def _on_mouse_changed(self):
        self._mouse_l_count.setText(str(self._counter.mouse_left_count))
        self._mouse_l_freq.setText(f"{self._counter.mouse_left_freq:.1f}")
        self._mouse_m_count.setText(str(self._counter.mouse_middle_count))
        self._mouse_m_freq.setText(f"{self._counter.mouse_middle_freq:.1f}")
        self._mouse_r_count.setText(str(self._counter.mouse_right_count))
        self._mouse_r_freq.setText(f"{self._counter.mouse_right_freq:.1f}")
        self._mouse_total_label.setText(str(self._counter.mouse_total_count))

    def _show_save_popup(self, text: str):
        self._save_popup.setText(f"  {text}  ")
        # Position at bottom center
        popup_w = max(self._save_popup.sizeHint().width(), 160)
        self._save_popup.setFixedWidth(popup_w)
        x = (self.width() - popup_w) // 2
        y = self.height() - 80
        self._save_popup.move(x, y)
        self._save_popup.show()
        self._save_timer.start(2000)

    def _toggle_recording(self):
        if self._counter.recording:
            self._counter.stop_recording()
        else:
            self._counter.start_recording()

    def _open_settings(self):
        if self._settings_dialog is None:
            self._settings_dialog = SettingsDialog(self._counter, self)
        self._settings_dialog.exec()

    def _update_indicator(self):
        color = "#00ff66" if self._counter.recording else "#ff4444"
        self._indicator.setStyleSheet(
            f"background-color: {color}; border-radius: 5px;"
        )

    def _update_start_btn_style(self):
        if self._counter.recording:
            self._start_btn.setStyleSheet(
                "QPushButton { background-color: #ff4444; color: #000000; "
                "font-size: 13px; font-weight: bold; border-radius: 4px; }"
                "QPushButton:hover { background-color: #cc3333; }"
            )
        else:
            self._start_btn.setStyleSheet(
                "QPushButton { background-color: #ff8c00; color: #000000; "
                "font-size: 13px; font-weight: bold; border-radius: 4px; }"
                "QPushButton:hover { background-color: #cc6600; }"
            )

    def closeEvent(self, event):
        """Override close: save data and hide to system tray."""
        self._counter.save_data()
        event.ignore()
        self.hide()

    def resizeEvent(self, event):
        """Reposition save popup on resize."""
        if self._save_popup.isVisible():
            popup_w = self._save_popup.width()
            x = (self.width() - popup_w) // 2
            y = self.height() - 80
            self._save_popup.move(x, y)
        super().resizeEvent(event)
