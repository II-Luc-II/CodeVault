from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QTabWidget,
    QWidget,
    QCheckBox,
    QComboBox,
    QSpinBox,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QDialogButtonBox,
    QMessageBox,
)

from services.settings_service import settings
from services.backup_service import BACKUP_DIR


class PreferencesDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Préférences — CodeVault")
        self.setMinimumSize(550, 350)

        self.setup_ui()
        self.load_settings()

    # ==========================================
    # INTERFACE
    # ==========================================

    def setup_ui(self):

        layout = QVBoxLayout(self)

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_general_tab(),
            "Général"
        )

        self.tabs.addTab(
            self.create_appearance_tab(),
            "Apparence"
        )

        self.tabs.addTab(
            self.create_editor_tab(),
            "Éditeur"
        )

        self.tabs.addTab(
            self.create_backup_tab(),
            "Sauvegardes"
        )

        layout.addWidget(self.tabs)

        # Boutons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.RestoreDefaults
        )

        buttons.button(
            QDialogButtonBox.StandardButton.Save
        ).setText("Enregistrer")

        buttons.button(
            QDialogButtonBox.StandardButton.Cancel
        ).setText("Annuler")

        buttons.button(
            QDialogButtonBox.StandardButton.RestoreDefaults
        ).setText("Valeurs par défaut")

        buttons.accepted.connect(self.save_settings)
        buttons.rejected.connect(self.reject)

        buttons.button(
            QDialogButtonBox.StandardButton.RestoreDefaults
        ).clicked.connect(self.reset_settings)

        layout.addWidget(buttons)

    # ==========================================
    # ONGLET GÉNÉRAL
    # ==========================================

    def create_general_tab(self):

        widget = QWidget()
        layout = QVBoxLayout(widget)

        self.remember_geometry = QCheckBox(
            "Mémoriser la taille et la position de la fenêtre"
        )

        layout.addWidget(self.remember_geometry)
        layout.addStretch()

        return widget

    # ==========================================
    # ONGLET APPARENCE
    # ==========================================

    def create_appearance_tab(self):

        widget = QWidget()
        layout = QFormLayout(widget)

        self.theme_input = QComboBox()

        self.theme_input.addItem("Sombre", "dark")
        self.theme_input.addItem("Clair", "light")
        self.theme_input.addItem("Système", "system")

        layout.addRow(
            "Thème de l'application :",
            self.theme_input
        )

        return widget

    # ==========================================
    # ONGLET ÉDITEUR
    # ==========================================

    def create_editor_tab(self):

        widget = QWidget()
        layout = QFormLayout(widget)

        # Taille de la police
        self.font_size_input = QSpinBox()
        self.font_size_input.setRange(8, 32)
        self.font_size_input.setSuffix(" pt")

        # Coloration syntaxique
        self.syntax_theme_input = QComboBox()

        syntax_themes = [
            ("Automatique", "auto"),

            # Thèmes sombres
            ("Monokai", "monokai"),
            ("Dracula", "dracula"),
            ("One Dark", "one-dark"),
            ("GitHub Dark", "github-dark"),
            ("Nord", "nord"),
            ("Material", "material"),
            ("Solarized Dark", "solarized-dark"),
            ("Gruvbox Dark", "gruvbox-dark"),
            ("Night Owl", "night-owl"),
            ("Zenburn", "zenburn"),

            # Thèmes clairs
            ("Visual Studio", "vs"),
            ("Friendly", "friendly"),
            ("Xcode", "xcode"),
            ("Solarized Light", "solarized-light"),
            ("Gruvbox Light", "gruvbox-light"),
            ("Tango", "tango"),
            ("Default", "default"),
        ]

        for label, value in syntax_themes:
            self.syntax_theme_input.addItem(label, value)

        layout.addRow(
            "Taille de la police :",
            self.font_size_input
        )

        layout.addRow(
            "Coloration syntaxique :",
            self.syntax_theme_input
        )

        return widget

    # ==========================================
    # ONGLET SAUVEGARDES
    # ==========================================

    def create_backup_tab(self):

        widget = QWidget()
        layout = QFormLayout(widget)

        self.automatic_backup = QCheckBox(
            "Sauvegarder au démarrage"
        )

        self.max_backups_input = QSpinBox()
        self.max_backups_input.setRange(1, 100)

        self.backup_directory_input = QLineEdit()

        self.backup_directory_input.setPlaceholderText(
            str(BACKUP_DIR)
        )

        browse_button = QPushButton("Parcourir...")

        browse_button.clicked.connect(
            self.select_backup_directory
        )

        directory_layout = QHBoxLayout()

        directory_layout.addWidget(
            self.backup_directory_input
        )

        directory_layout.addWidget(browse_button)

        layout.addRow(self.automatic_backup)

        layout.addRow(
            "Sauvegardes à conserver :",
            self.max_backups_input
        )

        layout.addRow(
            "Dossier de sauvegarde :",
            directory_layout
        )

        return widget

    # ==========================================
    # CHOIX DU DOSSIER
    # ==========================================

    def select_backup_directory(self):

        current_directory = (
            self.backup_directory_input.text().strip()
            or str(BACKUP_DIR)
        )

        directory = QFileDialog.getExistingDirectory(
            self,
            "Choisir le dossier des sauvegardes",
            current_directory
        )

        if directory:

            self.backup_directory_input.setText(
                directory
            )

    # ==========================================
    # CHARGEMENT DES PRÉFÉRENCES
    # ==========================================

    def load_settings(self, defaults=False):

        def get(key):

            if defaults:
                return settings.DEFAULTS[key]

            return settings.get(key)

        self.remember_geometry.setChecked(
            get("general/remember_geometry")
        )

        self.theme_input.setCurrentIndex(
            max(
                0,
                self.theme_input.findData(
                    get("appearance/theme")
                )
            )
        )

        self.font_size_input.setValue(
            get("editor/font_size")
        )

        self.syntax_theme_input.setCurrentIndex(
            max(
                0,
                self.syntax_theme_input.findData(
                    get("editor/syntax_theme")
                )
            )
        )

        self.automatic_backup.setChecked(
            get("backup/automatic")
        )

        self.max_backups_input.setValue(
            get("backup/max_backups")
        )

        self.backup_directory_input.setText(
            get("backup/directory")
        )

    # ==========================================
    # ENREGISTREMENT DES PRÉFÉRENCES
    # ==========================================

    def save_settings(self):

        values = {
            "general/remember_geometry":
                self.remember_geometry.isChecked(),

            "appearance/theme":
                self.theme_input.currentData(),

            "editor/font_size":
                self.font_size_input.value(),

            "editor/syntax_theme":
                self.syntax_theme_input.currentData(),

            "backup/automatic":
                self.automatic_backup.isChecked(),

            "backup/max_backups":
                self.max_backups_input.value(),

            "backup/directory":
                self.backup_directory_input.text().strip(),
        }

        for key, value in values.items():

            settings.set(key, value)

        self.accept()

    # ==========================================
    # VALEURS PAR DÉFAUT
    # ==========================================

    def reset_settings(self):

        confirmation = QMessageBox.question(
            self,
            "Réinitialiser les préférences",
            "Voulez-vous rétablir les paramètres par défaut ?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:

            self.load_settings(defaults=True)
