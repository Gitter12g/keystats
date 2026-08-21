import os
import sys

from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QPixmap, QAction
from PyQt6.QtCore import QCoreApplication, QByteArray

from key_counter import KeyCounter
from main_window import MainWindow
from icon_data import ICON_PNG_BASE64


def load_app_icon() -> QIcon:
    """Load application icon from embedded base64 data."""
    import base64
    png_data = base64.b64decode(ICON_PNG_BASE64)
    pixmap = QPixmap()
    if pixmap.loadFromData(png_data, "PNG"):
        return QIcon(pixmap)

    # Fallback: try loading from file
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    path = os.path.join(base_dir, "keyfreq_icon.png")
    if os.path.exists(path):
        icon = QIcon(path)
        if not icon.isNull():
            return icon

    return QIcon()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("KeyStats")

    icon = load_app_icon()
    if not icon.isNull():
        app.setWindowIcon(icon)

    # Create core logic
    counter = KeyCounter()

    # Create main window
    window = MainWindow(counter)
    window.setWindowIcon(icon)
    window.show()

    # System tray
    tray = QSystemTrayIcon(icon, app)
    tray.setToolTip("Keyboard & Mouse Counter")

    tray_menu = QMenu()
    show_action = QAction("Show", app)
    quit_action = QAction("Quit", app)
    tray_menu.addAction(show_action)
    tray_menu.addAction(quit_action)
    tray.setContextMenu(tray_menu)

    def show_window():
        window.show()
        window.raise_()
        window.activateWindow()

    show_action.triggered.connect(show_window)
    quit_action.triggered.connect(app.quit)

    def on_tray_activated(reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            show_window()

    tray.activated.connect(on_tray_activated)
    tray.show()

    # Save data on quit
    app.aboutToQuit.connect(counter.save_data)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
