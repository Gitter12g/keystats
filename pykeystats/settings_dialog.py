from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox,
)
from PyQt6.QtCore import Qt


class SwitchCheckBox(QCheckBox):
    """A QCheckBox styled as a toggle switch."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QCheckBox::indicator {
                width: 40px;
                height: 20px;
                border-radius: 10px;
                background-color: #333333;
                subcontrol-position: center;
            }
            QCheckBox::indicator:checked {
                background-color: #ff8c00;
            }
            QCheckBox::indicator::unchecked {
                background-color: #333333;
            }
        """)


class SettingsDialog(QDialog):
    """Settings dialog with auto-startup and always-on-top toggles."""

    def __init__(self, counter, parent=None):
        super().__init__(parent)
        self._counter = counter
        self.setWindowTitle("Settings")
        self.setMinimumWidth(280)
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a1a;
                color: #e0e0e0;
            }
            QLabel {
                color: #e0e0e0;
                font-size: 15px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(16, 16, 16, 16)

        # Auto startup row
        row1 = QHBoxLayout()
        row1.setSpacing(10)
        label1 = QLabel("开机启动")
        row1.addWidget(label1)
        row1.addStretch()
        self._auto_start_cb = SwitchCheckBox()
        self._auto_start_cb.setChecked(counter.auto_startup)
        self._auto_start_cb.toggled.connect(lambda on: counter.set_auto_startup(on))
        row1.addWidget(self._auto_start_cb)
        layout.addLayout(row1)

        # Always on top row
        row2 = QHBoxLayout()
        row2.setSpacing(10)
        label2 = QLabel("置于顶层")
        row2.addWidget(label2)
        row2.addStretch()
        self._always_on_top_cb = SwitchCheckBox()
        self._always_on_top_cb.setChecked(counter.always_on_top)
        self._always_on_top_cb.toggled.connect(lambda on: counter.set_always_on_top(on))
        row2.addWidget(self._always_on_top_cb)
        layout.addLayout(row2)
