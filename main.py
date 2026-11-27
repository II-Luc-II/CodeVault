import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from views.main_window import MainWindow

from database.connection import init_db
from database.migrations import migrate_database

from services.category_service import init_categories
from services.backup_service import create_backup
from services.theme_service import apply_theme
from services.settings_service import settings
from services.history_service import init_snippet_history


def main():

    # ==========================================
    # INITIALISATION DE L'APPLICATION
    # ==========================================

    QApplication.setAttribute(
        Qt.ApplicationAttribute.AA_DontUseNativeMenuBar,
        True
    )

    app = QApplication(sys.argv)

    app.setApplicationName("CodeVault")
    app.setOrganizationName("CodeVault")
    app.setStyle("Fusion")

    # ==========================================
    # INITIALISATION DE LA BASE DE DONNÉES
    # ==========================================

    init_db()
    migrate_database()
    init_categories()

    # Initialisation de l'historique
    history_count = init_snippet_history()

    if history_count:
        print(
            f"Historique initialisé pour "
            f"{history_count} code(s)."
        )

    # ==========================================
    # SAUVEGARDE AUTOMATIQUE
    # ==========================================

    if settings.get("backup/automatic"):

        try:

            backup_path = create_backup()

            print(f"Sauvegarde créée : {backup_path}")

        except Exception as error:

            print(f"Erreur de sauvegarde : {error}")

    else:

        print("Sauvegarde automatique désactivée.")

    # ==========================================
    # CHARGEMENT DU THÈME
    # ==========================================

    apply_theme()

    # ==========================================
    # FENÊTRE PRINCIPALE
    # ==========================================

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()