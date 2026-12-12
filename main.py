"""Entry point. main.py -> theme.py -> UI/*.ui -> workspaces/*.py."""
import sys
from utils.dependencies import preflight

# Check before importing Qt or any workspace dependencies.
if __name__ == "__main__" and not preflight():
    sys.exit(1)

from PyQt6 import uic
from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QApplication, QMainWindow, QDialog
from theme import apply_application_theme
from utils.paths import asset, ui_file
from utils.settings import Settings
from utils.splash import StartupSplash
from workspaces.robot_workspace import RobotWorkspaceController

class MainWindow(QMainWindow):
    def __init__(self, progress=None):
        super().__init__()
        progress = progress or (lambda percent, message: None)
        progress(30, "Loading window layout...")
        uic.loadUi(ui_file("main_window.ui"), self)
        self.setWindowTitle("Wild Thumper Control Station — v0.5 — Development")
        self.setWindowIcon(QIcon(asset("app_icon.png")))
        self.resize(1280, 800)
        self.headerLogo.setPixmap(QPixmap(asset("app_icon.png")).scaled(58, 58, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        for button, icon in ((self.homeButton, "home.svg"), (self.settingsButton, "settings.svg"), (self.helpButton, "help.svg")):
            button.setIcon(QIcon(asset(icon)))
            button.setIconSize(QSize(26, 26))
        progress(55, "Building robot workspace...")
        self.robot = RobotWorkspaceController()
        self.stackedWidget.addWidget(self.robot)
        self.stackedWidget.setCurrentWidget(self.robot)
        self.homeButton.clicked.connect(self.show_home)
        self.settingsButton.clicked.connect(self.robot.show_settings)
        self.helpButton.clicked.connect(self.show_help)
        self.statusBar().showMessage("Ready — connect XBee or select Simulation")
        progress(90, "Finishing up...")

    def show_home(self):
        self.robot.stop()
        self.robot.tabs.setCurrentIndex(0)
        self.robot.setFocus()

    def show_help(self):
        self.robot.stop()
        dialog = QDialog(self)
        uic.loadUi(ui_file("help_dialog.ui"), dialog)
        dialog.setWindowIcon(QIcon(asset("app_icon.png")))
        dialog.logoLabel.setPixmap(QPixmap(asset("app_icon.png")).scaled(
            220, 220, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation))
        dialog.closeButton.clicked.connect(dialog.accept)
        dialog.exec()

    def closeEvent(self, event):
        self.robot.shutdown()
        super().closeEvent(event)

def main():
    app = QApplication(sys.argv)
    app.setOrganizationName("WildThumper")
    app.setApplicationName("ControlStation")
    app.setWindowIcon(QIcon(asset("app_icon.png")))
    apply_application_theme(app)
    settings = Settings()
    splash = StartupSplash(settings.app.get("app_name"), settings.app.get("tagline"), settings.app.get("version"))
    splash.show()
    splash.update(10, "Loading application resources...")
    window = MainWindow(progress=splash.update)
    splash.finish(window, delay_ms=0)
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
