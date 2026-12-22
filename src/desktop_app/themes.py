"""
🎨 THE ENGINE UI Themes

Shared stylesheets for desktop interfaces, using THE ENGINE's black,
charcoal, silver and red palette.
"""

from __future__ import annotations

import os
import tempfile

# Color palette
COLORS = {
    "bg_primary": "#09090b",
    "bg_secondary": "#18181b",
    "bg_tertiary": "#27272a",
    "bg_card": "#18181b",
    "bg_hover": "#3f3f46",
    
    "accent_primary": "#dc2626",
    "accent_secondary": "#ef4444",
    "accent_glow": "rgba(220, 38, 38, 0.15)",
    "accent_muted": "#7f1d1d",
    
    "text_primary": "#f4f4f5",
    "text_secondary": "#a1a1aa",
    "text_muted": "#71717a",
    
    "border": "#3f3f46",
    "border_glow": "rgba(220, 38, 38, 0.3)",
    
    "success": "#a1a1aa",
    "success_light": "#e4e4e7",
    "warning": "#dc2626",
    "warning_light": "#ef4444",
    "error": "#ef4444",
    "error_light": "#f87171",
}

CHAT_THEME_STYLESHEET = f"""
    QMainWindow#chatWindow, QWidget#phoneShell {{ background: transparent; }}
    QWidget#chatSurface {{
        background: {COLORS['bg_primary']}; border: 1px solid {COLORS['border']};
        border-radius: 28px;
    }}
    QWidget#chatSurface QWidget {{ background: transparent; }}
    QLabel#chatEyebrow {{ color: {COLORS['text_muted']}; font-size: 10px; letter-spacing: 2px; }}
    QLabel#chatName {{ color: {COLORS['text_primary']}; font-size: 24px; font-weight: 600; }}
    QLabel#chatCapsule {{
        color: {COLORS['accent_secondary']}; background: {COLORS['bg_secondary']};
        border: 1px solid {COLORS['border_glow']}; border-radius: 12px;
        padding: 5px 12px; font-size: 10px; letter-spacing: 2px;
    }}
    QPushButton#chatWindowControl {{
        color: {COLORS['text_secondary']}; background: transparent; border: none;
        border-radius: 18px; padding: 0; font-size: 19px; min-width: 36px;
    }}
    QPushButton#chatWindowControl:hover {{ background: {COLORS['bg_hover']}; color: {COLORS['text_primary']}; }}
    QPushButton#chatWindowControl:focus {{ border: 1px solid {COLORS['accent_primary']}; }}
    QLabel#chatEmptyTitle {{ font-size: 24px; font-weight: 600; color: {COLORS['text_primary']}; }}
    QLabel#chatEmptyDetail {{ font-size: 13px; color: {COLORS['text_secondary']}; }}
    QWidget#chatSurface QWidget#chatComposer {{ background: {COLORS['bg_secondary']}; border: 1px solid {COLORS['border']}; border-radius: 22px; }}
    QWidget#chatSurface QLabel#chatHomeIndicator {{ background: {COLORS['text_muted']}; border-radius: 2px; }}
    QScrollBar:vertical {{ background: transparent; width: 5px; margin: 0; }}
    QScrollBar::handle:vertical {{ background: {COLORS['border']}; border-radius: 2px; min-height: 28px; }}
"""


# Comprehensive Qt stylesheet for the desktop interface
JARVIS_THEME_STYLESHEET = """
    QWidget#download_card {
        background-color: #18181b;
        border: 1px solid #3f3f46;
        border-radius: 12px;
    }
    QMainWindow, QDialog, QWizard, QWizardPage {
        background-color: #09090b;
    }
    
    QWidget {
        background-color: #09090b;
        color: #f4f4f5;
        font-family: '.AppleSystemUIFont', 'Segoe UI', sans-serif;
    }
    
    QLabel {
        color: #f4f4f5;
        background: transparent;
    }
    
    QLabel#title {
        font-size: 18px;
        font-weight: 600;
        color: #f4f4f5;
    }
    
    QLabel#subtitle {
        font-size: 12px;
        color: #71717a;
    }
    
    QLabel#section_title {
        font-size: 16px;
        font-weight: bold;
        color: #ef4444;
    }
    
    QTextEdit, QPlainTextEdit {
        background-color: #18181b;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 10px;
        padding: 12px;
        selection-background-color: rgba(220, 38, 38, 0.3);
        selection-color: #ef4444;
    }
    
    QTextEdit:focus, QPlainTextEdit:focus {
        border-color: #dc2626;
    }
    
    QLineEdit {
        background-color: #18181b;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 8px;
        padding: 8px 12px;
        selection-background-color: rgba(220, 38, 38, 0.3);
    }
    
    QLineEdit:focus {
        border-color: #dc2626;
    }
    
    QLineEdit::placeholder {
        color: #71717a;
    }
    
    QPushButton {
        background-color: #3f3f46;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
    }
    
    QPushButton:hover {
        background-color: #3f3f46;
        border-color: #dc2626;
        color: #ef4444;
    }
    
    QPushButton:pressed {
        background-color: rgba(220, 38, 38, 0.15);
    }
    
    QPushButton:disabled {
        background-color: #18181b;
        color: #71717a;
        border-color: #3f3f46;
    }
    
    QPushButton#primary {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 #dc2626, stop:1 #b91c1c);
        color: #09090b;
        border: none;
        font-weight: 600;
    }
    
    QPushButton#primary:hover {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 #ef4444, stop:1 #dc2626);
    }
    
    QPushButton#primary:disabled {
        background: #3f3f46;
        color: #71717a;
    }
    
    QPushButton#danger {
        background-color: #3f3f46;
        border-color: #ef4444;
        color: #ef4444;
    }
    
    QPushButton#danger:hover {
        background-color: rgba(239, 68, 68, 0.15);
        border-color: #f87171;
        color: #f87171;
    }
    
    QComboBox {
        background-color: #18181b;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 8px;
        padding: 8px 12px;
        min-width: 120px;
    }
    
    QComboBox:hover {
        border-color: #dc2626;
    }
    
    QComboBox::drop-down {
        border: none;
        width: 24px;
    }
    
    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid #71717a;
        margin-right: 8px;
    }
    
    QComboBox QAbstractItemView {
        background-color: #18181b;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 8px;
        selection-background-color: rgba(220, 38, 38, 0.15);
        selection-color: #ef4444;
    }
    
    QCheckBox {
        color: #f4f4f5;
        spacing: 8px;
        background: transparent;
    }
    
    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border: 1px solid #3f3f46;
        border-radius: 4px;
        background-color: transparent;
    }
    
    QCheckBox::indicator:hover {
        border-color: #dc2626;
    }
    
    QCheckBox::indicator:checked {
        background-color: #dc2626;
        border-color: #dc2626;
    }
    
    QRadioButton {
        color: #f4f4f5;
        spacing: 8px;
        background: transparent;
    }
    
    QRadioButton::indicator {
        width: 18px;
        height: 18px;
        border: 1px solid #3f3f46;
        border-radius: 9px;
        background-color: #18181b;
    }
    
    QRadioButton::indicator:hover {
        border-color: #dc2626;
    }
    
    QRadioButton::indicator:checked {
        background-color: #dc2626;
        border-color: #dc2626;
    }
    
    QProgressBar {
        background-color: #18181b;
        border: 1px solid #3f3f46;
        border-radius: 6px;
        height: 8px;
        text-align: center;
    }
    
    QProgressBar::chunk {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 #dc2626, stop:1 #ef4444);
        border-radius: 5px;
    }
    
    QScrollArea {
        background: transparent;
        border: none;
    }
    
    QScrollBar:vertical {
        background-color: #18181b;
        width: 10px;
        border-radius: 5px;
        margin: 0;
    }
    
    QScrollBar::handle:vertical {
        background-color: #3f3f46;
        border-radius: 5px;
        min-height: 30px;
    }
    
    QScrollBar::handle:vertical:hover {
        background-color: #dc2626;
    }
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0;
    }
    
    QScrollBar:horizontal {
        background-color: #18181b;
        height: 10px;
        border-radius: 5px;
    }
    
    QScrollBar::handle:horizontal {
        background-color: #3f3f46;
        border-radius: 5px;
        min-width: 30px;
    }
    
    QScrollBar::handle:horizontal:hover {
        background-color: #dc2626;
    }
    
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0;
    }
    
    QGroupBox {
        background-color: #18181b;
        border: 1px solid #3f3f46;
        border-radius: 12px;
        margin-top: 12px;
        padding: 16px;
        padding-top: 24px;
        font-weight: 500;
    }
    
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 16px;
        padding: 0 8px;
        color: #a1a1aa;
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    QTabWidget::pane {
        background-color: #18181b;
        border: 1px solid #3f3f46;
        border-radius: 12px;
        top: -1px;
    }
    
    QTabBar::tab {
        background-color: #18181b;
        color: #a1a1aa;
        border: 1px solid #3f3f46;
        border-bottom: none;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        padding: 10px 20px;
        margin-right: 2px;
    }
    
    QTabBar::tab:selected {
        background-color: #18181b;
        color: #ef4444;
        border-color: #3f3f46;
        border-bottom-color: #18181b;
    }
    
    QTabBar::tab:hover:!selected {
        background-color: #3f3f46;
        color: #f4f4f5;
    }
    
    QSpinBox, QDoubleSpinBox {
        background-color: #18181b;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 8px;
        padding: 8px 12px;
    }
    
    QSpinBox:focus, QDoubleSpinBox:focus {
        border-color: #dc2626;
    }
    
    QSpinBox::up-button, QDoubleSpinBox::up-button,
    QSpinBox::down-button, QDoubleSpinBox::down-button {
        background-color: #3f3f46;
        border: none;
        width: 20px;
    }

    QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
    QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
        background-color: #dc2626;
    }

    
    QListWidget {
        background-color: #18181b;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 10px;
        padding: 8px;
    }
    
    QListWidget::item {
        padding: 8px 12px;
        border-radius: 6px;
    }
    
    QListWidget::item:selected {
        background-color: rgba(220, 38, 38, 0.15);
        color: #ef4444;
    }
    
    QListWidget::item:hover:!selected {
        background-color: #3f3f46;
    }
    
    QMessageBox {
        background-color: #09090b;
    }
    
    QMessageBox QLabel {
        color: #f4f4f5;
    }
    
    QToolTip {
        background-color: #18181b;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 6px;
        padding: 6px 10px;
    }
    
    QMenu {
        menu-scrollable: 1;
        background-color: #18181b;
        color: #f4f4f5;
        border: 1px solid #3f3f46;
        border-radius: 8px;
        padding: 4px;
    }
    
    QMenu::item {
        padding: 8px 24px;
        border-radius: 4px;
    }
    
    QMenu::item:selected {
        background-color: rgba(220, 38, 38, 0.15);
        color: #ef4444;
    }
    
    QMenu::item:disabled {
        color: #71717a;
    }

    QMenu::separator {
        height: 1px;
        background-color: #3f3f46;
        margin: 4px 8px;
    }
    
    /* Wizard-specific styles */
    QWizard QPushButton {
        min-width: 100px;
    }
    
    QWizard QLabel#qt_watermark_label {
        background: transparent;
    }
    
    /* Card-style container */
    QFrame#card {
        background-color: #18181b;
        border: 1px solid #3f3f46;
        border-radius: 12px;
        padding: 16px;
    }
"""


WIZARD_STYLESHEET = f"""
    QWizard {{ background: {COLORS['bg_primary']}; }}
    QWizard QFrame#card {{
        background: {COLORS['bg_secondary']};
        border: 1px solid {COLORS['border']}; border-radius: 14px; padding: 0;
    }}
    QWizard QLabel#title {{
        color: {COLORS['text_primary']}; font-size: 28px; font-weight: 700;
    }}
    QWizard QLabel#subtitle {{
        color: {COLORS['text_secondary']}; font-size: 14px;
    }}
    QWizard QLabel#setupBrand {{
        color: {COLORS['accent_primary']}; font-size: 11px; font-weight: 700;
    }}
    QWizard QFrame#card[selected="true"] {{
        border-color: {COLORS['accent_primary']};
        background: {COLORS['bg_tertiary']};
    }}
    QWizard QLabel#setupStage {{
        color: {COLORS['text_muted']}; font-size: 11px; padding: 6px 10px;
        border-bottom: 2px solid {COLORS['border']};
    }}
    QWizard QLabel#setupStage[active="true"] {{
        color: {COLORS['text_primary']}; border-color: {COLORS['accent_primary']};
    }}
    QWizard QLabel#section_title {{
        color: {COLORS['text_primary']}; font-size: 15px; font-weight: 600;
    }}
    QWizard QPushButton {{ padding: 9px 16px; min-width: 80px; }}
    QWizard QPushButton#setupNext {{
        background: {COLORS['accent_primary']}; color: {COLORS['bg_primary']};
        border: none; font-weight: 600;
    }}
    QWizard QPushButton#setupNext:disabled {{
        background: {COLORS['bg_tertiary']}; color: {COLORS['text_muted']};
    }}
    QWizard QComboBox QLineEdit {{ padding: 0; border: none; background: transparent; }}
    QWizard QScrollArea {{ border: none; background: transparent; }}
"""


_CHECKMARK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 18">'
    '<path d="M4 9l3.5 3.5L14 5" stroke="#09090b" stroke-width="2.5" '
    'stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
)

_RADIO_DOT_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 18">'
    '<circle cx="9" cy="9" r="4" fill="#09090b"/></svg>'
)

_ARROW_UP_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 12">'
    '<path d="M2.5 7.5L6 4l3.5 3.5" stroke="#a1a1aa" stroke-width="1.5" '
    'stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
)

_ARROW_DOWN_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 12">'
    '<path d="M2.5 4.5L6 8l3.5-3.5" stroke="#a1a1aa" stroke-width="1.5" '
    'stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
)

# Cached icon paths (created once per process)
_icon_dir: str | None = None


_ICON_STYLESHEET_TEMPLATE = """
    QCheckBox::indicator:checked {{
        image: url({check});
    }}
    QRadioButton::indicator:checked {{
        image: url({radio});
    }}
    QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{
        image: url({arrow_up});
        width: 10px;
        height: 10px;
    }}
    QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
        image: url({arrow_down});
        width: 10px;
        height: 10px;
    }}
"""


def _ensure_icons() -> dict[str, str]:
    """Write indicator SVGs to a temp directory, return {name: path} mapping."""
    global _icon_dir
    if _icon_dir is None:
        _icon_dir = tempfile.mkdtemp(prefix="jarvis_theme_")

    icons = {
        "check": _CHECKMARK_SVG,
        "radio": _RADIO_DOT_SVG,
        "arrow_up": _ARROW_UP_SVG,
        "arrow_down": _ARROW_DOWN_SVG,
    }
    paths: dict[str, str] = {}
    for name, svg in icons.items():
        path = os.path.join(_icon_dir, f"{name}.svg")
        if not os.path.exists(path):
            with open(path, "w") as f:
                f.write(svg)
        paths[name] = path.replace("\\", "/")
    return paths


def apply_theme(widget) -> None:
    """Apply THE ENGINE theme, including SVG-based indicator icons."""
    icons = _ensure_icons()
    icon_css = _ICON_STYLESHEET_TEMPLATE.format(**icons)
    widget.setStyleSheet(JARVIS_THEME_STYLESHEET + icon_css)
