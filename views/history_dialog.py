from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QWidget,
    QMessageBox,
    QPlainTextEdit,
)

from services.history_service import (
    get_versions,
    get_version,
    compare_versions,
    restore_version,
)

from services.settings_service import settings
from services.theme_service import get_current_theme

from widgets.code_editor import CodeEditor


class HistoryDialog(QDialog):

    def __init__(self, snippet_id, parent=None):

        super().__init__(parent)

        self.snippet_id = snippet_id
        self.restored = False
        self.versions = []

        self.setWindowTitle(
            "Historique des versions — CodeVault"
        )

        self.resize(1000, 650)
        self.setMinimumSize(750, 450)

        self.setup_ui()
        self.load_versions()

    # ==========================================
    # INTERFACE GRAPHIQUE
    # ==========================================

    def setup_ui(self):

        layout = QVBoxLayout(self)

        title = QLabel("Historique des versions")

        title.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        layout.addWidget(title)

        self.info_label = QLabel()
        layout.addWidget(self.info_label)

        splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        splitter.setChildrenCollapsible(False)

        # ======================================
        # LISTE DES VERSIONS
        # ======================================

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        left_layout.addWidget(
            QLabel("Versions enregistrées")
        )

        self.versions_list = QListWidget()

        left_layout.addWidget(self.versions_list)

        # ======================================
        # APERÇU DU CODE
        # ======================================

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        self.version_title = QLabel(
            "Sélectionnez une version"
        )

        right_layout.addWidget(self.version_title)

        self.version_description = QLabel()
        self.version_description.setWordWrap(True)

        right_layout.addWidget(
            self.version_description
        )

        self.code_editor = CodeEditor()
        self.code_editor.setReadOnly(True)

        right_layout.addWidget(self.code_editor)

        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)

        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([250, 750])

        layout.addWidget(splitter)

        # ======================================
        # BOUTONS
        # ======================================

        buttons_layout = QHBoxLayout()

        self.compare_button = QPushButton(
            "Comparer avec la dernière version"
        )

        self.restore_button = QPushButton(
            "Restaurer cette version"
        )

        self.restore_button.setObjectName(
            "saveButton"
        )

        self.close_button = QPushButton("Fermer")

        self.compare_button.setEnabled(False)
        self.restore_button.setEnabled(False)

        buttons_layout.addWidget(
            self.compare_button
        )

        buttons_layout.addStretch()

        buttons_layout.addWidget(
            self.restore_button
        )

        buttons_layout.addWidget(
            self.close_button
        )

        layout.addLayout(buttons_layout)

        # ======================================
        # SIGNAUX
        # ======================================

        self.versions_list.currentItemChanged.connect(
            self.display_version
        )

        self.compare_button.clicked.connect(
            self.compare_selected_version
        )

        self.restore_button.clicked.connect(
            self.restore_selected_version
        )

        self.close_button.clicked.connect(
            self.reject
        )

        self.apply_editor_preferences()

    # ==========================================
    # PRÉFÉRENCES DE L'ÉDITEUR
    # ==========================================

    def apply_editor_preferences(self):

        theme = get_current_theme()

        font = self.code_editor.font()

        font.setPointSize(
            settings.get("editor/font_size")
        )

        self.code_editor.setFont(font)
        self.code_editor.update_tab_width()
        self.code_editor.update_line_number_area_width()

        self.code_editor.set_theme(theme)

        syntax_theme = settings.get(
            "editor/syntax_theme"
        )

        if syntax_theme == "auto":

            syntax_theme = (
                "vs"
                if theme == "light"
                else "monokai"
            )

        self.code_editor.set_syntax_theme(
            syntax_theme
        )

    # ==========================================
    # CHARGEMENT DES VERSIONS
    # ==========================================

    def load_versions(self):

        self.versions_list.clear()

        self.versions = get_versions(
            self.snippet_id
        )

        self.info_label.setText(
            f"{len(self.versions)} version(s) enregistrée(s)"
        )

        for index, version in enumerate(self.versions):

            date = version.created_at.strftime(
                "%d/%m/%Y à %H:%M"
            )

            label = f"Version {version.version_number}"

            if index == 0:

                label += " — Actuelle"

            item = QListWidgetItem(
                f"{label}\n{date} UTC"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                version.id
            )

            item.setToolTip(
                version.change_note or ""
            )

            self.versions_list.addItem(item)

        if self.versions:

            self.versions_list.setCurrentRow(0)

    # ==========================================
    # AFFICHAGE D'UNE VERSION
    # ==========================================

    def display_version(self, current, previous=None):

        if current is None:

            self.compare_button.setEnabled(False)
            self.restore_button.setEnabled(False)

            self.code_editor.clear()

            return

        version_id = current.data(
            Qt.ItemDataRole.UserRole
        )

        version = get_version(version_id)

        if version is None:

            return

        self.version_title.setText(
            f"{version.title} — Version "
            f"{version.version_number}"
        )

        self.version_description.setText(
            version.change_note or ""
        )

        self.code_editor.set_language(
            version.language
        )

        self.code_editor.setPlainText(
            version.code
        )

        is_latest = (
            version.id == self.versions[0].id
        )

        self.compare_button.setEnabled(
            not is_latest
        )

        self.restore_button.setEnabled(
            not is_latest
        )

    # ==========================================
    # COMPARAISON DES VERSIONS
    # ==========================================

    def compare_selected_version(self):

        current = self.versions_list.currentItem()

        if current is None or not self.versions:

            return

        old_version_id = current.data(
            Qt.ItemDataRole.UserRole
        )

        latest_version_id = self.versions[0].id

        try:

            differences = compare_versions(
                old_version_id,
                latest_version_id
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur",
                str(error)
            )

            return

        dialog = QDialog(self)

        dialog.setWindowTitle(
            "Comparaison des versions"
        )

        dialog.resize(900, 600)

        layout = QVBoxLayout(dialog)

        editor = QPlainTextEdit()

        editor.setReadOnly(True)

        editor.setFont(
            self.code_editor.font()
        )

        editor.setPlainText(
            differences
            or "Aucune différence dans le code source."
        )

        layout.addWidget(editor)

        close_button = QPushButton("Fermer")

        close_button.clicked.connect(
            dialog.accept
        )

        layout.addWidget(close_button)

        dialog.exec()

    # ==========================================
    # RESTAURATION D'UNE VERSION
    # ==========================================

    def restore_selected_version(self):

        current = self.versions_list.currentItem()

        if current is None:

            return

        version_id = current.data(
            Qt.ItemDataRole.UserRole
        )

        version = get_version(version_id)

        if version is None:

            return

        answer = QMessageBox.question(
            self,
            "Restaurer une version",
            (
                f"Souhaites-tu restaurer la version "
                f"{version.version_number} ?\n\n"
                "La version actuelle sera conservée "
                "dans l'historique."
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:

            return

        try:

            restore_version(version_id)

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur de restauration",
                str(error)
            )

            return

        self.restored = True

        QMessageBox.information(
            self,
            "Restauration terminée",
            "La version a été restaurée avec succès."
        )

        self.accept()