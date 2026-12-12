"""Start-up splash screen.

Why a splash? Building a big window (loading drivers, opening files) can take seconds.
Showing a window with a progress bar straight away tells the user the app is alive.

Usage (see main.py):
    splash = StartupSplash()
    splash.show()
    splash.update(40, "Loading...")     # call as start-up progresses
    ...
    splash.finish(main_window)          # closes the splash, shows the main window
"""
from PyQt6 import uic
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QApplication, QWidget

from theme import apply_splash_theme
from utils.paths import asset, ui_file


class StartupSplash(QWidget):
    def __init__(self, app_name="Qt Template", tagline="", version=""):
        super().__init__()
        uic.loadUi(ui_file("splash_screen.ui"), self)
        self.setWindowFlags(Qt.WindowType.SplashScreen | Qt.WindowType.FramelessWindowHint)   # no title bar, no taskbar entry
        self.backgroundImage.setPixmap(QPixmap(asset("splash_background.png")))
        self.setWindowTitle(app_name or "Wild Thumper Control Station")
        self.versionText.setText(f"v{version or '0.5'} — Development")
        screen = QApplication.primaryScreen()
        if screen:
            area = screen.availableGeometry()
            self.move(area.center() - self.rect().center())
        apply_splash_theme(self)
        self.update(0, "Starting...")

    def update(self, percent, message):
        """Set the bar and text, then let Qt repaint right now.

        processEvents() is needed because start-up work runs on the GUI thread and would
        otherwise block painting until it finished."""
        self.loadingProgress.setValue(int(percent))
        self.loadingText.setText(message)
        QApplication.processEvents()

    def finish(self, window, delay_ms=0):
        """Show 100%, then swap the splash for the main window."""
        self.update(100, "Ready")

        def swap():
            window.show()
            self.close()
        QTimer.singleShot(delay_ms, swap)
