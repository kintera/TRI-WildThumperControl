"""Application theme: one place that owns every colour and every stylesheet (QSS).

How it works
------------
* PALETTE holds the colour tokens. Change a value here and the whole app follows.
* QSS is a normal Qt stylesheet written with $token placeholders; string.Template
  fills them in from PALETTE (so CSS braces never clash with Python formatting).
* A widget opts in to a special look through a dynamic property called "role".
  In Qt Designer: select the widget, click the green "+" in the Property Editor,
  choose Dynamic Property > String, name it  role  and give it a value such as
  Primary. The rule  QPushButton[role="Primary"]  below then applies to it.
* Dynamic state (ready / error pills) is done with a *property* + re-polish, see
  set_status(). Never hard-code colours inside .ui files or workspace code.
"""
from string import Template

from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QApplication, QGraphicsDropShadowEffect

PALETTE = {
    # surfaces (dark to light)
    "bg":          "#100c20",   # window background
    "surface":     "#19112d",   # group boxes, tabs
    "surface_alt": "#211539",   # buttons, table headers
    "field":       "#100a20",   # text inputs
    "console":     "#0c0818",   # log / console areas
    # lines
    "border":      "#49346a",
    "border_soft": "#33244d",
    # text
    "text":        "#f4efff",
    "text_dim":    "#b8afd1",
    "text_off":    "#817696",
    # brand accent (purple)
    "accent":      "#6325a8",
    "accent_hi":   "#8537d0",
    "accent_line": "#bc69ff",
    "accent_text": "#d5b2ff",
    # status
    "ok":          "#50f0a8",
    "ok_bg":       "#052f28",
    "warn":        "#ffc857",
    "error":       "#ff7a8a",
    "error_bg":    "#481d25",
}

QSS = Template(r"""
/* ---------- base ---------- */
QMainWindow, QWidget, QDialog { background: $bg; color: $text; font-size: 10pt; }
QLabel { background: transparent; }
QToolTip { background: $surface_alt; color: $text; border: 1px solid $accent_line; padding: 4px; }

/* ---------- headings (set objectName in Designer) ---------- */
QLabel[role="PageTitle"]    { color: $accent_text; font-size: 26pt; font-weight: 650; letter-spacing: 6px; }
QLabel[role="PageSubtitle"] { color: $text_dim; font-size: 12pt; }
QLabel[role="SectionTitle"] { color: $accent_text; font-size: 15pt; font-weight: 650; }
QLabel[role="Hint"]         { color: $text_dim; }
QLabel[role="FooterText"]   { color: $text_dim; font-size: 9pt; letter-spacing: 2px; }
QLabel[role="HeaderTagline"] { color: $accent_text; font-size: 11pt; font-weight: 600; letter-spacing: 4px; }

/* ---------- containers ---------- */
QGroupBox { background: $surface; border: 1px solid $border; border-radius: 7px; margin-top: 12px; padding: 10px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; }
QTabWidget::pane { background: $bg; border: 1px solid $border; }
QTabBar::tab { background: $surface; border: 1px solid $border; padding: 8px 14px; color: $text_dim; }
QTabBar::tab:selected { background: #5721ae; color: white; border-color: #8b55ef; }

/* ---------- buttons ---------- */
QPushButton { background: $surface_alt; border: 1px solid #583b80; border-radius: 5px; padding: 7px 12px; }
QPushButton:hover { background: #30204c; border-color: #7b4ed1; }
QPushButton:pressed { background: #291740; }
QPushButton:disabled { color: $text_off; background: #1c1628; border-color: $border_soft; }
QPushButton[role="Primary"] { background: $accent; border-color: $accent_line; font-weight: 600; }
QPushButton[role="Primary"]:hover { background: $accent_hi; }
QPushButton[role="Danger"]  { background: #553034; border-color: #7c464d; }
QPushButton[role="BackButton"] { color: #cdb0ff; border-color: #67439e; font-weight: 600; }
QPushButton[role="BackButton"]:hover { color: white; background: rgba(87, 33, 174, 190); border-color: #b77cff; }

/* ---------- inputs ---------- */
QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox { background: $field; border: 1px solid #583b80; border-radius: 4px; padding: 6px; }
QComboBox:disabled, QLineEdit:disabled, QSpinBox:disabled { color: $text_off; background: #1c1628; }
QCheckBox { spacing: 7px; }
QProgressBar { background: $field; border: 1px solid $border; border-radius: 5px; text-align: center; height: 18px; }
QProgressBar::chunk { background: $accent; border-radius: 4px; }

/* ---------- data views ---------- */
QPlainTextEdit { background: $console; border: 1px solid $border; font-family: Consolas, monospace; color: #dce3eb; }
QTableWidget, QTableView { background: #170e29; alternate-background-color: #201333; border: 1px solid $border;
                           gridline-color: $border_soft; selection-background-color: #47207f; }
QHeaderView::section { background: $surface_alt; border: 0; border-right: 1px solid $border; padding: 7px; font-weight: 600; }

/* ---------- top bar + status bar ---------- */
QFrame[role="TopBar"] { background: #120b26; border: 0; border-bottom: 2px solid #a64df0; }
QPushButton[role="TopNavButton"] { background: transparent; color: #c9c9dd; border: 0; border-radius: 0; padding: 34px 8px 4px 8px; font-size: 9pt; }
QPushButton[role="TopNavButton"]:hover { color: white; background: rgba(91, 36, 183, 70); border-bottom: 3px solid #a96fff; }
QStatusBar { background: $console; color: $text_dim; border-top: 1px solid $border_soft; }

/* ---------- selection cards on the home page ---------- */
QFrame[role="Card"] { background: rgba(13, 18, 38, 220); border: 2px solid #8a55e8; border-radius: 14px; }
QFrame[role="Card"]:hover { background: rgba(21, 27, 53, 235); border-color: #b67cff; }
QFrame[role="CardDivider"] { background: rgba(177, 112, 255, 220); border: none; min-width: 2px; max-width: 2px; }
QLabel[role="CardName"] { color: white; font-size: 18pt; font-weight: 600; }
QLabel[role="CardText"] { color: #c0c6dc; font-size: 11pt; }
QPushButton[role="CardOpen"] { color: #d9b7ff; background: transparent; border: 1px solid #7651ba; border-radius: 7px; font-size: 12pt; font-weight: 600; }
QPushButton[role="CardOpen"]:hover { color: white; background: #5721ae; border-color: #b77cff; }

/* ---------- status pills: <label>.setProperty("state", "ok") then re-polish (see set_status) ---------- */
QLabel[role="StatusPill"] { border-radius: 14px; padding: 4px 12px; font-weight: 700; color: #e3e3e8; background: #4e4e54; border: 1px solid #a8a8b0; }
QLabel[role="StatusPill"][state="ok"]    { color: $ok;    background: $ok_bg;    border-color: #36d997; }
QLabel[role="StatusPill"][state="error"] { color: $error; background: $error_bg; border-color: #a64a5a; }
QLabel[role="StatusPill"][state="warn"]  { color: $warn;  background: #3a2d0a;   border-color: #b98f26; }
""").substitute(PALETTE)


def apply_application_theme(app: QApplication):
    """Call once at start-up, before any window is created."""
    app.setStyle("Fusion")          # Fusion renders QSS consistently on every OS
    app.setStyleSheet(QSS)


def set_status(label, state):
    """Colour a QLabel[role="StatusPill"]. state: 'ok' | 'warn' | 'error' | '' (neutral).

    Qt only re-evaluates a stylesheet when asked, so after changing the dynamic
    property we unpolish/polish the widget."""
    label.setProperty("state", state)
    label.style().unpolish(label)
    label.style().polish(label)


def add_card_shadow(widget, blur=28, alpha=150):
    """Soft drop shadow used on the home-page cards."""
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setOffset(0, 6)
    effect.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(effect)


# ---------- splash screen (separate sheet: the splash is shown before the main window exists) ----------
SPLASH_QSS = Template(r"""
QWidget#SplashScreen { background: $bg; }
QWidget#overlayWidget { background: transparent; }
QLabel { background: transparent; color: $text; }
QLabel[role="SplashTitle"]   { font-size: 44pt; font-weight: 700; color: #f5f2ff; letter-spacing: 4px; }
QLabel[role="SplashTagline"] { font-size: 10pt; font-weight: 600; letter-spacing: 3px; color: $accent_text; }
QLabel[role="SplashText"]    { font-size: 11pt; color: #ddd5f5; padding-bottom: 4px; }
QLabel[role="SplashFooter"]  { font-size: 8pt; color: $text_dim; }
QProgressBar { background: rgba(6, 8, 20, 210); border: 1px solid #6d4ca8; border-radius: 7px; height: 14px; color: white; text-align: center; }
QProgressBar::chunk { border-radius: 6px; background: #7b42df; }
""").substitute(PALETTE)


def apply_splash_theme(splash):
    splash.setStyleSheet(SPLASH_QSS)

# Instrument palette: all custom-painted colors remain here.
COLORS = {'C0': '#526578', 'C1': '#142231', 'C2': '#99aebf', 'C3': '#e2e8f0', 'C4': '#53e3a7', 'C5': '#21e5f4', 'C6': '#9879c1', 'C7': '#182533', 'C8': '#e1e9ef', 'C9': '#367da7', 'C10': '#8a633d', 'C11': 'white', 'C12': '#ffd26a', 'C13': '#65788c', 'C14': '#dbe5ed', 'C15': '#55d69c'}
COLORS.update(C0=PALETTE["border"], C1=PALETTE["field"], C2=PALETTE["text_dim"], C3=PALETTE["text"], C7=PALETTE["surface"], C8=PALETTE["text"], C13=PALETTE["border"], C14=PALETTE["text_dim"])
QSS += "\nQPushButton#stopButton { background: #842c3b; color: white; font-weight: bold; }\n"
COLORS['reverse'] = PALETTE['error']

SENSOR_COLORS = (PALETTE['ok'], PALETTE['warn'], PALETTE['error'], COLORS['C2'])

SENSOR_BACKGROUNDS = ('#15382b', '#3b3218', '#411e28', '#232833')

# Map pill background opacity; text, LED and outline stay opaque.
SENSOR_PILL_ALPHA = 165

# Compact status legend directly below the robot map.
QSS += Template(r"""
QFrame[role="SensorLegendBar"] { background: $surface; border: 1px solid $border; border-radius: 5px; }
QLabel[role="SensorLegend"] { background: transparent; font-size: 9pt; font-weight: 600; }
QLabel[role="SensorLegend"][state="ok"] { color: $ok; }
QLabel[role="SensorLegend"][state="warn"] { color: $warn; }
QLabel[role="SensorLegend"][state="error"] { color: $error; }
QLabel[role="SensorLegend"][state="offline"] { color: $text_dim; }
""").substitute(PALETTE)

# Compact sensor summary pills; map opacity is independent.
QSS += Template(r"""
QLabel[role="SensorStatusPill"] { border-radius: 12px; padding: 3px 9px; font-size: 9pt; font-weight: 600; color: $text_dim; background: $surface_alt; border: 1px solid $border; }
QLabel[role="SensorStatusPill"][state="ok"] { color: $ok; background: $ok_bg; border-color: $ok; }
QLabel[role="SensorStatusPill"][state="warn"] { color: $warn; background: #3a2d0a; border-color: $warn; }
QLabel[role="SensorStatusPill"][state="error"] { color: $error; background: $error_bg; border-color: $error; }
""").substitute(PALETTE)

# Branded splash: the live controls cover the illustrated loading area.
SPLASH_QSS += """
QFrame#loadingPanel { background: #160e2d; border: 0; border-radius: 5px; }
QLabel[role="SplashText"] { font-size: 10pt; color: #eef0f7; padding: 0; }
QLabel[role="SplashFooter"] { font-size: 8pt; color: #b9a8dc; }
QProgressBar { background: #160e2a; border: 2px solid #925cff; border-radius: 10px; height: 19px; }
QProgressBar::chunk { background: #00dbe8; border-radius: 8px; }
"""

# Splash-inspired HUD accents; safety colors above retain their original semantics.
PALETTE.update(cyan="#21e5f4", hud_grid="#32204d", hud_major="#523374", hud_ring="#a77ae1")
COLORS.update(hud_grid=PALETTE['hud_grid'], hud_major=PALETTE['hud_major'], hud_ring=PALETTE['hud_ring'])
QSS += Template(r"""
QFrame[role="TopBar"] { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #1c0e36,stop:0.6 #130b26,stop:1 #24103c); border-bottom: 2px solid $accent_line; }
QLabel[role="BrandTitle"] { color: $text; font-size: 19pt; font-weight: 800; font-style: italic; }
QLabel[role="HeaderTagline"] { color: $cyan; font-size: 10pt; font-weight: 600; letter-spacing: 2px; }
QLabel[role="InstrumentTitle"] { color: $accent_text; font-weight: 600; }
QPushButton[role="TopNavButton"] { padding: 6px; color: $text; border-bottom: 2px solid transparent; }
QPushButton[role="TopNavButton"]:hover { background: $surface_alt; border-bottom: 2px solid $cyan; }
QTabWidget::pane { border: 1px solid $border; border-top: 1px solid $accent_line; }
QTabBar::tab:selected { background: $surface_alt; border: 1px solid $accent_line; border-bottom: 2px solid $cyan; color: $cyan; }
QPushButton[role="Primary"] { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #7031b8,stop:1 #432075); border: 1px solid $accent_line; color: $text; }
QPushButton[role="Primary"]:hover { background: $accent_hi; border-color: $cyan; }
QPushButton[role="Primary"]:disabled { background: $surface; border-color: $border_soft; color: $text_off; }
QComboBox:focus, QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus { border-color: $cyan; }
QComboBox QAbstractItemView { background: $surface; color: $text; selection-background-color: $accent; }
QSlider::groove:horizontal { height: 5px; background: $border_soft; border-radius: 2px; }
QSlider::sub-page:horizontal { background: $cyan; border-radius: 2px; }
QSlider::handle:horizontal { background: $accent_text; border: 1px solid $accent_line; width: 13px; margin: -5px 0; border-radius: 5px; }
QSlider:disabled::sub-page:horizontal { background: $border; }
QSlider:disabled::handle:horizontal { background: $text_off; border-color: $border; }
QProgressBar::chunk { background: $cyan; }
QMenu { background: $surface; border: 1px solid $border; }
QMenu::item:selected { background: $accent; color: $text; }
QStatusBar { border-top: 1px solid $border; }
""").substitute(PALETTE)
