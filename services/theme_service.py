from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from services.settings_service import settings


BASE_DIR = Path(__file__).resolve().parent.parent

ASSETS_DIR = BASE_DIR / "assets"


def get_current_theme():

    theme = settings.get("appearance/theme")

    if theme == "system":

        color_scheme = (
            QApplication.styleHints().colorScheme()
        )

        if color_scheme == Qt.ColorScheme.Dark:
            return "dark"

        return "light"

    return theme


def apply_theme():

    app = QApplication.instance()

    if app is None:
        return

    theme = get_current_theme()

    filename = (
        "light.qss"
        if theme == "light"
        else "style.qss"
    )

    style_path = ASSETS_DIR / filename

    if not style_path.is_file():
        raise FileNotFoundError(
            f"Thème introuvable : {style_path}"
        )

    app.setStyleSheet(
        style_path.read_text(encoding="utf-8")
    )

    return theme