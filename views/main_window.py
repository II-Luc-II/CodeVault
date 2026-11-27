from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QLabel,
    QLineEdit,
    QSplitter,
    QComboBox,
    QCheckBox,
    QMessageBox,
    QTreeWidget,
    QTreeWidgetItem,
    QInputDialog,
    QMenu,
    QToolButton,
    QFileDialog,
)

from PySide6.QtCore import Qt

from services.category_service import (
    get_categories,
    create_category,
    rename_category,
    delete_category,
)

from services.snippet_service import (
    get_snippets,
    get_snippet,
    save_snippet,
    delete_snippet,
)

from widgets.code_editor import CodeEditor

from PySide6.QtCore import Qt, QUrl

from PySide6.QtGui import (
    QKeySequence,
    QAction,
    QDesktopServices,
)

from pathlib import Path
from datetime import datetime

from services.export_service import (
    export_library,
    import_library,
)

from services.backup_service import (
    create_backup,
    restore_backup,
    get_backup_dir
)

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices

from views.preferences_dialog import PreferencesDialog
from services.settings_service import settings

from services.theme_service import apply_theme

from views.history_dialog import HistoryDialog


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("CodeVault")
        self.resize(1200, 800)
        self.setMinimumSize(800, 500)

        self.current_snippet_id = None
        self.saved_state = None

        self.setup_ui()
        self.load_categories()
        self.connect_signals()
        self.setup_menu()
        self.apply_preferences()
        self.load_snippets()
        self.mark_as_saved()

        # Restaurer la configuration de la fenêtre
        self.restore_window_settings()

    # ==========================================
    # INTERFACE GRAPHIQUE
    # ==========================================

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        # Barre de recherche
        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Rechercher un morceau de code..."
        )

        self.add_button = QPushButton("+ Nouveau code")


        toolbar.addWidget(self.search_input)
        toolbar.addWidget(self.add_button)

        main_layout.addLayout(toolbar)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)

        # ------------------------------------------
        # COLONNE DES CATÉGORIES
        # ------------------------------------------

        sidebar = QWidget()
        sidebar_layout = QVBoxLayout(sidebar)

        # En-tête des catégories
        category_toolbar = QHBoxLayout()

        category_toolbar.addWidget(QLabel("CATÉGORIES"))
        category_toolbar.addStretch()

        self.add_category_button = QToolButton()
        self.add_category_button.setText("+")
        self.add_category_button.setToolTip(
            "Ajouter une catégorie"
        )

        category_toolbar.addWidget(
            self.add_category_button
        )

        sidebar_layout.addLayout(category_toolbar)

        # Arborescence des catégories
        self.categories = QTreeWidget()

        self.categories.setHeaderHidden(True)
        self.categories.setIndentation(18)
        self.categories.setAnimated(True)

        self.categories.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )

        sidebar_layout.addWidget(self.categories)

        # ------------------------------------------
        # COLONNE DES SNIPPETS
        # ------------------------------------------

        snippets_widget = QWidget()
        snippets_layout = QVBoxLayout(snippets_widget)

        snippets_layout.addWidget(QLabel("MES CODES"))

        self.snippets_list = QListWidget()

        snippets_layout.addWidget(self.snippets_list)

        # ------------------------------------------
        # ÉDITEUR
        # ------------------------------------------

        editor_widget = QWidget()
        editor_layout = QVBoxLayout(editor_widget)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Titre du code")

        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText(
            "Description"
        )

        # Catégorie et langage
        options_layout = QHBoxLayout()

        self.category_input = QComboBox()

        self.language_input = QComboBox()
        self.language_input.addItems([
            "Python",
            "JavaScript",
            "HTML",
            "CSS",
            "SQL",
            "JSON",
            "Bash",
            "PHP",
            "Java",
            "C",
            "C++",
            "YAML",
            "XML",
            "Markdown",
            "Texte",
        ])

        options_layout.addWidget(QLabel("Catégorie"))
        options_layout.addWidget(self.category_input)

        options_layout.addWidget(QLabel("Langage"))
        options_layout.addWidget(self.language_input)

        # Tags
        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText(
            "Tags : django, api, sécurité..."
        )

        # Favoris
        self.favorite_input = QCheckBox(
            "Ajouter aux favoris"
        )

        # Zone de code
        self.code_editor = CodeEditor()

        editor_layout.addWidget(self.title_input)
        editor_layout.addWidget(self.description_input)
        editor_layout.addLayout(options_layout)
        editor_layout.addWidget(self.tags_input)
        editor_layout.addWidget(self.favorite_input)
        editor_layout.addWidget(self.code_editor)

        # ==========================================
        # BOUTONS
        # ==========================================

        buttons_layout = QHBoxLayout()

        # Création des boutons
        self.delete_button = QPushButton("Supprimer")
        self.history_button = QPushButton("Historique")
        self.copy_button = QPushButton("Copier")
        self.save_button = QPushButton("Enregistrer")

        # Styles personnalisés
        self.delete_button.setObjectName("deleteButton")
        self.save_button.setObjectName("saveButton")

        # Infobulle
        self.history_button.setToolTip(
            "Consulter les anciennes versions du code"
        )

        # Désactivation initiale
        self.delete_button.setEnabled(False)
        self.history_button.setEnabled(False)

        # Disposition des boutons
        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addWidget(self.history_button)

        buttons_layout.addStretch()

        buttons_layout.addWidget(self.copy_button)
        buttons_layout.addWidget(self.save_button)

        editor_layout.addLayout(buttons_layout)

        # ==========================================
        # ASSEMBLAGE DES TROIS COLONNES
        # ==========================================

        self.splitter.addWidget(sidebar)
        self.splitter.addWidget(snippets_widget)
        self.splitter.addWidget(editor_widget)

        # Gestion du redimensionnement
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 0)
        self.splitter.setStretchFactor(2, 1)

        # Largeurs initiales
        self.splitter.setSizes([200, 250, 750])

        main_layout.addWidget(self.splitter)

        self.statusBar().showMessage("CodeVault — Prêt")

    # ==========================================
    # CONNEXION DES ÉVÉNEMENTS
    # ==========================================

    def connect_signals(self):

        self.save_button.clicked.connect(self.save_current_snippet)

        self.copy_button.clicked.connect(self.copy_code)

        self.delete_button.clicked.connect(
            self.delete_current_snippet
        )

        self.search_input.textChanged.connect(
            self.load_snippets
        )

        self.categories.currentItemChanged.connect(
            self.load_snippets
        )

        self.snippets_list.currentItemChanged.connect(
            self.display_snippet
        )

        self.language_input.currentTextChanged.connect(
            self.code_editor.set_language
        )

        self.add_category_button.clicked.connect(
            lambda: self.add_category()
        )

        self.categories.customContextMenuRequested.connect(
            self.category_context_menu
        )

        self.add_button.clicked.connect(
            lambda: self.new_snippet()
        )

        # Détection des modifications

        self.title_input.textChanged.connect(
            self.update_window_title
        )

        self.description_input.textChanged.connect(
            self.update_window_title
        )

        self.code_editor.textChanged.connect(
            self.update_window_title
        )

        self.tags_input.textChanged.connect(
            self.update_window_title
        )

        self.category_input.currentIndexChanged.connect(
            self.update_window_title
        )

        self.language_input.currentIndexChanged.connect(
            self.update_window_title
        )

        self.favorite_input.toggled.connect(
            self.update_window_title
        )

        self.history_button.clicked.connect(
            self.open_history
        )

    # ==========================================
    # CATÉGORIES
    # ==========================================

    def load_categories(self):

        self.categories.blockSignals(True)
        self.category_input.blockSignals(True)

        self.categories.clear()
        self.category_input.clear()

        # Tous les codes
        all_item = QTreeWidgetItem(["Tous les codes"])

        all_item.setData(
            0,
            Qt.ItemDataRole.UserRole,
            "all"
        )

        self.categories.addTopLevelItem(all_item)

        # Favoris
        favorite_item = QTreeWidgetItem(["★ Favoris"])

        favorite_item.setData(
            0,
            Qt.ItemDataRole.UserRole,
            "favorites"
        )

        self.categories.addTopLevelItem(favorite_item)

        self.category_input.addItem(
            "Sans catégorie",
            None
        )

        categories = get_categories()

        children_map = {}

        for category in categories:
            children_map.setdefault(
                category.parent_id,
                []
            ).append(category)

        def add_children(parent_id, parent_item=None, depth=0):

            for category in children_map.get(parent_id, []):

                item = QTreeWidgetItem(
                    [f"📁 {category.name}"]
                )

                item.setData(
                    0,
                    Qt.ItemDataRole.UserRole,
                    category.id
                )

                if parent_item is None:

                    self.categories.addTopLevelItem(item)

                else:

                    parent_item.addChild(item)

                prefix = "    " * depth

                self.category_input.addItem(
                    f"{prefix}{category.name}",
                    category.id
                )

                add_children(
                    category.id,
                    item,
                    depth + 1
                )

        add_children(None)

        self.categories.expandAll()

        self.categories.setCurrentItem(all_item)

        self.categories.blockSignals(False)
        self.category_input.blockSignals(False)

    def add_category(self, parent_id=None):

        name, accepted = QInputDialog.getText(
            self,
            "Nouvelle catégorie",
            "Nom de la catégorie :"
        )

        if not accepted or not name.strip():
            return

        try:

            create_category(
                name,
                parent_id=parent_id
            )

            self.refresh_categories()

            self.statusBar().showMessage(
                "Catégorie créée.",
                3000
            )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Erreur",
                str(error)
            )

    def edit_category(self, category_id, current_name):

        name, accepted = QInputDialog.getText(
            self,
            "Renommer la catégorie",
            "Nouveau nom :",
            text=current_name
        )

        if not accepted or not name.strip():
            return

        try:

            rename_category(category_id, name)

            self.refresh_categories()

        except Exception as error:

            QMessageBox.warning(
                self,
                "Erreur",
                str(error)
            )

    def remove_category(self, category_id):

        confirmation = QMessageBox.question(
            self,
            "Supprimer la catégorie",
            "Voulez-vous supprimer cette catégorie ?\n\n"
            "Les codes associés seront conservés.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:

            delete_category(category_id)

            self.refresh_categories()

            self.statusBar().showMessage(
                "Catégorie supprimée.",
                3000
            )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Erreur",
                str(error)
            )

    def refresh_categories(self):

        current_category_id = (
            self.category_input.currentData()
        )

        self.load_categories()

        index = self.category_input.findData(
            current_category_id
        )

        self.category_input.setCurrentIndex(
            max(0, index)
        )

        self.load_snippets()

    def category_context_menu(self, position):

        item = self.categories.itemAt(position)

        menu = QMenu(self)

        add_action = menu.addAction(
            "Ajouter une catégorie"
        )

        add_action.triggered.connect(
            lambda: self.add_category()
        )

        if item is not None:

            category_id = item.data(
                0,
                Qt.ItemDataRole.UserRole
            )

            if isinstance(category_id, int):
                menu.addSeparator()

                sub_action = menu.addAction(
                    "Ajouter une sous-catégorie"
                )

                rename_action = menu.addAction(
                    "Renommer"
                )

                delete_action = menu.addAction(
                    "Supprimer"
                )

                sub_action.triggered.connect(
                    lambda: self.add_category(category_id)
                )

                rename_action.triggered.connect(
                    lambda: self.edit_category(
                        category_id,
                        item.text(0).removeprefix("📁 ")
                    )
                )

                delete_action.triggered.connect(
                    lambda: self.remove_category(category_id)
                )

        menu.exec(
            self.categories.viewport().mapToGlobal(
                position
            )
        )

    # ==========================================
    # CHARGEMENT DES SNIPPETS
    # ==========================================

    def load_snippets(self, *_):

        selected_category = self.categories.currentItem()

        category_id = None
        favorites = False

        if selected_category:

            value = selected_category.data(
                0,
                Qt.ItemDataRole.UserRole
            )

            if value == "favorites":
                favorites = True

            elif value != "all":
                category_id = value

        snippets = get_snippets(
            category_id=category_id,
            search=self.search_input.text().strip(),
            favorites=favorites,
        )

        self.snippets_list.blockSignals(True)
        self.snippets_list.clear()

        for snippet in snippets:

            title = snippet.title

            if snippet.is_favorite:
                title = f"★ {title}"

            item = QListWidgetItem(title)

            item.setData(
                Qt.ItemDataRole.UserRole,
                snippet.id
            )

            self.snippets_list.addItem(item)

            if snippet.id == self.current_snippet_id:
                self.snippets_list.setCurrentItem(item)

        self.snippets_list.blockSignals(False)

        self.statusBar().showMessage(
            f"{len(snippets)} morceau(x) de code"
        )

    # ==========================================
    # NOUVEAU SNIPPET
    # ==========================================

    def new_snippet(self, *, force=False):

        if not force:
            if not self.confirm_unsaved_changes():
                return

        self.current_snippet_id = None

        self.snippets_list.setCurrentRow(-1)

        self.title_input.clear()
        self.description_input.clear()
        self.code_editor.clear()
        self.tags_input.clear()

        self.language_input.setCurrentIndex(0)
        self.category_input.setCurrentIndex(0)
        self.favorite_input.setChecked(False)

        selected = self.categories.currentItem()

        if selected:

            category_id = selected.data(
                0,
                Qt.ItemDataRole.UserRole
            )

            index = self.category_input.findData(category_id)

            if index >= 0:
                self.category_input.setCurrentIndex(index)

        self.delete_button.setEnabled(False)

        self.title_input.setFocus()

        self.statusBar().showMessage("Nouveau morceau de code")

        self.mark_as_saved()

    # ==========================================
    # AFFICHER UN SNIPPET
    # ==========================================

    def display_snippet(self, current, previous=None):

        if current is None:
            return

        snippet_id = current.data(
            Qt.ItemDataRole.UserRole
        )

        if snippet_id == self.current_snippet_id:
            return

        if not self.confirm_unsaved_changes():

            self.categories.blockSignals(True)
            self.snippets_list.blockSignals(True)

            self.snippets_list.setCurrentRow(-1)

            for index in range(self.snippets_list.count()):

                item = self.snippets_list.item(index)

                if item.data(
                        Qt.ItemDataRole.UserRole
                ) == self.current_snippet_id:
                    self.snippets_list.setCurrentItem(item)
                    break

            self.snippets_list.blockSignals(False)
            self.categories.blockSignals(False)

            return

        snippet = get_snippet(snippet_id)

        if snippet is None:
            return

        self.current_snippet_id = snippet.id

        self.title_input.setText(snippet.title)

        self.description_input.setText(
            snippet.description or ""
        )

        self.code_editor.setPlainText(snippet.code)

        self.tags_input.setText(snippet.tags or "")

        self.favorite_input.setChecked(
            bool(snippet.is_favorite)
        )

        category_index = self.category_input.findData(
            snippet.category_id
        )

        self.category_input.setCurrentIndex(
            max(0, category_index)
        )

        language_index = self.language_input.findText(
            snippet.language,
            Qt.MatchFlag.MatchFixedString
        )

        self.language_input.setCurrentIndex(
            max(0, language_index)
        )

        self.delete_button.setEnabled(True)
        self.history_button.setEnabled(True)

        self.mark_as_saved()

        self.load_snippets()

    # ==========================================
    # MODIFICATIONS NON ENREGISTRÉES
    # ==========================================

    def get_form_state(self):

        return {
            "title": self.title_input.text(),
            "description": self.description_input.text(),
            "code": self.code_editor.toPlainText(),
            "language": self.language_input.currentText(),
            "category_id": self.category_input.currentData(),
            "tags": self.tags_input.text(),
            "is_favorite": self.favorite_input.isChecked(),
        }

    def has_unsaved_changes(self):

        if self.saved_state is None:
            return False

        return self.get_form_state() != self.saved_state

    def mark_as_saved(self):

        self.saved_state = self.get_form_state()

        self.update_window_title()

    def update_window_title(self, *_):

        if self.has_unsaved_changes():

            self.setWindowTitle("CodeVault *")

        else:

            self.setWindowTitle("CodeVault")

    def confirm_unsaved_changes(self):

        if not self.has_unsaved_changes():
            return True

        dialog = QMessageBox(self)

        dialog.setIcon(QMessageBox.Icon.Warning)

        dialog.setWindowTitle(
            "Modifications non enregistrées"
        )

        dialog.setText(
            "Vous avez des modifications non enregistrées."
        )

        dialog.setInformativeText(
            "Voulez-vous les enregistrer avant de continuer ?"
        )

        # Boutons standards
        dialog.setStandardButtons(
            QMessageBox.StandardButton.Save
            | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel
        )

        # Traduction des boutons
        dialog.button(
            QMessageBox.StandardButton.Save
        ).setText("Enregistrer")

        dialog.button(
            QMessageBox.StandardButton.Discard
        ).setText("Ne pas enregistrer")

        dialog.button(
            QMessageBox.StandardButton.Cancel
        ).setText("Annuler")

        # Bouton sélectionné par défaut
        dialog.setDefaultButton(
            QMessageBox.StandardButton.Save
        )

        # Touche Échap
        dialog.setEscapeButton(
            QMessageBox.StandardButton.Cancel
        )

        result = dialog.exec()

        if result == QMessageBox.StandardButton.Save:
            return self.save_current_snippet()

        if result == QMessageBox.StandardButton.Discard:
            return True

        return False

    # ==========================================
    # ENREGISTRER
    # ==========================================

    def save_current_snippet(self):

        title = self.title_input.text().strip()

        code = self.code_editor.toPlainText()

        if not title:
            QMessageBox.warning(
                self,
                "Titre obligatoire",
                "Veuillez renseigner un titre."
            )

            return False

        if not code.strip():
            QMessageBox.warning(
                self,
                "Code obligatoire",
                "Veuillez saisir un morceau de code."
            )

            return False

        data = self.get_form_state()

        data["title"] = title

        try:

            self.current_snippet_id = save_snippet(
                data,
                self.current_snippet_id
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur",
                str(error)
            )

            return False

        self.title_input.setText(title)

        self.mark_as_saved()

        self.load_snippets()

        self.delete_button.setEnabled(True)

        self.statusBar().showMessage(
            "Code enregistré avec succès.",
            5000
        )

        return True

    # ==========================================
    # COPIER
    # ==========================================

    def copy_code(self):

        QApplication.clipboard().setText(
            self.code_editor.toPlainText()
        )

        self.statusBar().showMessage(
            "Code copié dans le presse-papiers.",
            3000
        )

    # ==========================================
    # SUPPRIMER
    # ==========================================

    def delete_current_snippet(self):

        if self.current_snippet_id is None:
            return

        confirmation = QMessageBox.question(
            self,
            "Supprimer le code",
            "Voulez-vous vraiment supprimer ce morceau de code ?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:

            try:
                delete_snippet(self.current_snippet_id)

            except Exception as error:

                QMessageBox.critical(
                    self,
                    "Erreur",
                    str(error)
                )

                return

            self.new_snippet(force=True)
            self.load_snippets()

            self.statusBar().showMessage(
                "Code supprimé.",
                3000
            )

    # ==========================================
    # FERMETURE DE L'APPLICATION
    # ==========================================

    def closeEvent(self, event):

        if self.confirm_unsaved_changes():

            self.save_window_settings()

            event.accept()

        else:

            event.ignore()

    # ==========================================
    # RACCOURCIS DE L'APPLICATION
    # ==========================================

    def focus_search(self):

        self.search_input.setFocus()
        self.search_input.selectAll()

    # ==========================================
    # MENU ACTIONS
    # ==========================================

    def add_menu_action(self, menu, title, callback, shortcut=None):

        action = QAction(title, self)

        action.triggered.connect(
            lambda checked=False: callback()
        )

        if shortcut is not None:
            action.setShortcut(shortcut)

        menu.addAction(action)

        return action

    def setup_menu(self):

        menu_bar = self.menuBar()

        menu_bar.setNativeMenuBar(False)
        menu_bar.setVisible(True)

        # ==========================================
        # FICHIER
        # ==========================================

        file_menu = menu_bar.addMenu("Fichier")

        self.add_menu_action(
            file_menu,
            "Nouveau code",
            self.new_snippet,
            QKeySequence.StandardKey.New
        )

        self.add_menu_action(
            file_menu,
            "Enregistrer",
            self.save_current_snippet,
            QKeySequence.StandardKey.Save
        )

        file_menu.addSeparator()

        self.add_menu_action(
            file_menu,
            "Importer une bibliothèque JSON",
            self.import_json,
            QKeySequence("Ctrl+Shift+I")
        )

        self.add_menu_action(
            file_menu,
            "Exporter la bibliothèque JSON",
            self.export_json,
            QKeySequence("Ctrl+Shift+E")
        )

        self.add_menu_action(
            file_menu,
            "Exporter le code actuel",
            self.export_current_code,
            QKeySequence("Ctrl+Alt+E")
        )

        file_menu.addSeparator()

        self.add_menu_action(
            file_menu,
            "Sauvegarder la base de données",
            self.backup_database,
            QKeySequence("Ctrl+Shift+B")
        )

        self.add_menu_action(
            file_menu,
            "Restaurer une sauvegarde",
            self.restore_database
        )

        self.add_menu_action(
            file_menu,
            "Ouvrir le dossier des sauvegardes",
            self.open_backup_folder
        )

        file_menu.addSeparator()

        quit_action = self.add_menu_action(
            file_menu,
            "Quitter CodeVault",
            self.close,
            QKeySequence("Ctrl+Q")
        )

        quit_action.setMenuRole(
            QAction.MenuRole.QuitRole
        )

        # ==========================================
        # ÉDITION
        # ==========================================

        edit_menu = menu_bar.addMenu("Édition")

        self.add_menu_action(
            edit_menu,
            "Annuler",
            self.code_editor.undo
        )

        self.add_menu_action(
            edit_menu,
            "Rétablir",
            self.code_editor.redo
        )

        edit_menu.addSeparator()

        self.add_menu_action(
            edit_menu,
            "Copier tout le code",
            self.copy_code,
            QKeySequence("Ctrl+Shift+C")
        )

        self.add_menu_action(
            edit_menu,
            "Rechercher",
            self.focus_search,
            QKeySequence.StandardKey.Find
        )

        edit_menu.addSeparator()

        self.add_menu_action(
            edit_menu,
            "Préférences...",
            self.open_preferences,
            QKeySequence("Ctrl+,")
        )

        # ==========================================
        # CATÉGORIES
        # ==========================================

        category_menu = menu_bar.addMenu("Catégories")

        self.add_menu_action(
            category_menu,
            "Nouvelle catégorie",
            self.add_category,
            QKeySequence("Ctrl+Shift+N")
        )

        category_menu.addSeparator()

        self.add_menu_action(
            category_menu,
            "Déplier toutes les catégories",
            self.categories.expandAll
        )

        self.add_menu_action(
            category_menu,
            "Replier toutes les catégories",
            self.categories.collapseAll
        )

        # ==========================================
        # AFFICHAGE
        # ==========================================

        view_menu = menu_bar.addMenu("Affichage")

        self.add_menu_action(
            view_menu,
            "Agrandir le texte",
            self.increase_font_size
        )

        self.add_menu_action(
            view_menu,
            "Réduire le texte",
            self.decrease_font_size
        )

        # ==========================================
        # AIDE
        # ==========================================

        help_menu = menu_bar.addMenu("Aide")

        about_action = self.add_menu_action(
            help_menu,
            "À propos de CodeVault",
            self.show_about
        )

        about_action.setMenuRole(
            QAction.MenuRole.AboutRole
        )

    def increase_font_size(self):

        self.code_editor.zoomIn(1)

        self.code_editor.update_tab_width()
        self.code_editor.update_line_number_area_width()
        self.code_editor.line_number_area.update()

    def decrease_font_size(self):

        if self.code_editor.font().pointSize() > 8:
            self.code_editor.zoomOut(1)

            self.code_editor.update_tab_width()
            self.code_editor.update_line_number_area_width()
            self.code_editor.line_number_area.update()

    def show_about(self):

        QMessageBox.about(
            self,
            "À propos de CodeVault",
            """
            <h1>CodeVault</h1>

            <p>Version 1.0.0-dev</p>

            <p>
                Gestionnaire personnel de morceaux de code.
            </p>

            <p>
                Organisez, recherchez et conservez
                vos ressources de développement.
            </p>

            <hr>

            <p><b>Technologies utilisées :</b></p>

            <ul>
                <li>Python</li>
                <li>PySide6 / Qt</li>
                <li>SQLAlchemy</li>
                <li>SQLite</li>
                <li>Pygments</li>
            </ul>

            <p>Compatible macOS, Windows et Linux.</p>
            """
        )

    # ==========================================
    # PRÉFÉRENCES
    # ==========================================

    def open_preferences(self):
        dialog = PreferencesDialog(self)

        if dialog.exec():
            self.apply_preferences()

            self.statusBar().showMessage(
                "Préférences enregistrées.",
                5000
            )

    # ==========================================
    # HISTORIQUE DES VERSIONS
    # ==========================================

    def open_history(self):

        if self.current_snippet_id is None:
            return

        if self.has_unsaved_changes():

            QMessageBox.warning(
                self,
                "Modifications non enregistrées",
                (
                    "Enregistre tes modifications avant "
                    "de consulter l'historique."
                )
            )

            return

        snippet_id = self.current_snippet_id

        dialog = HistoryDialog(
            snippet_id,
            self
        )

        dialog.exec()

        # Rafraîchissement après restauration
        if dialog.restored:

            self.current_snippet_id = None

            self.load_snippets()

            for index in range(
                self.snippets_list.count()
            ):

                item = self.snippets_list.item(index)

                item_id = item.data(
                    Qt.ItemDataRole.UserRole
                )

                if item_id == snippet_id:

                    self.snippets_list.setCurrentItem(item)

                    self.display_snippet(item)

                    break

            else:

                self.new_snippet(force=True)

            self.statusBar().showMessage(
                "Version restaurée avec succès.",
                5000
            )

    def apply_preferences(self):

        # Thème de l'application
        theme = apply_theme()

        # Taille de la police
        font_size = settings.get("editor/font_size")

        font = self.code_editor.font()
        font.setPointSize(font_size)

        self.code_editor.setFont(font)

        self.code_editor.update_tab_width()
        self.code_editor.update_line_number_area_width()

        # Thème de l'éditeur
        self.code_editor.set_theme(theme)

        # Coloration syntaxique
        syntax_theme = settings.get("editor/syntax_theme")

        if syntax_theme == "auto":
            syntax_theme = (
                "vs" if theme == "light"
                else "monokai"
            )

        self.code_editor.set_syntax_theme(syntax_theme)

        self.code_editor.line_number_area.update()

    # ==========================================
    # EXPORTATION DE LA BIBLIOTHÈQUE
    # ==========================================

    def export_json(self):

        if self.has_unsaved_changes():
            QMessageBox.warning(
                self,
                "Modifications non enregistrées",
                "Enregistrez vos modifications avant "
                "d'exporter la bibliothèque."
            )

            return

        filename = (
            f"CodeVault_{datetime.now():%Y-%m-%d}.json"
        )

        default_path = str(
            Path.home() / "Documents" / filename
        )

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Exporter la bibliothèque CodeVault",
            default_path,
            "Fichiers JSON (*.json)"
        )

        if not file_path:
            return

        if not file_path.lower().endswith(".json"):
            file_path += ".json"

        try:

            count = export_library(file_path)

            QMessageBox.information(
                self,
                "Exportation réussie",
                f"{count} code(s) exporté(s).\n\n"
                f"Fichier :\n{file_path}"
            )

            self.statusBar().showMessage(
                "Bibliothèque exportée.",
                5000
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur d'exportation",
                str(error)
            )

    # ==========================================
    # IMPORTATION DE LA BIBLIOTHÈQUE
    # ==========================================

    def import_json(self):

        if self.has_unsaved_changes():
            QMessageBox.warning(
                self,
                "Modifications non enregistrées",
                "Enregistrez vos modifications avant "
                "d'importer une bibliothèque."
            )

            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Importer une bibliothèque CodeVault",
            str(Path.home() / "Documents"),
            "Fichiers JSON (*.json)"
        )

        if not file_path:
            return

        try:

            result = import_library(file_path)

            self.refresh_categories()

            self.new_snippet(force=True)

            self.load_snippets()

            QMessageBox.information(
                self,
                "Importation terminée",
                f"Codes importés : {result['imported']}\n"
                f"Doublons ignorés : {result['skipped']}"
            )

            self.statusBar().showMessage(
                "Importation terminée.",
                5000
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur d'importation",
                str(error)
            )

    # ==========================================
    # EXPORTATION DU CODE SOURCE
    # ==========================================

    def export_current_code(self):

        code = self.code_editor.toPlainText()

        if not code.strip():
            QMessageBox.warning(
                self,
                "Exportation impossible",
                "Aucun code à exporter."
            )

            return

        extensions = {
            "Python": ".py",
            "JavaScript": ".js",
            "HTML": ".html",
            "CSS": ".css",
            "SQL": ".sql",
            "JSON": ".json",
            "Bash": ".sh",
            "PHP": ".php",
            "Java": ".java",
            "C": ".c",
            "C++": ".cpp",
            "YAML": ".yaml",
            "XML": ".xml",
            "Markdown": ".md",
            "Texte": ".txt",
        }

        language = self.language_input.currentText()

        extension = extensions.get(
            language,
            ".txt"
        )

        title = self.title_input.text().strip()

        filename = "".join(
            char if char.isalnum() or char in "-_"
            else "_"
            for char in title
        )

        filename = filename or "snippet"

        default_path = str(
            Path.home()
            / "Documents"
            / f"{filename}{extension}"
        )

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Exporter le code source",
            default_path,
            f"Fichier {language} (*{extension});;"
            "Tous les fichiers (*)"
        )

        if not file_path:
            return

        if not Path(file_path).suffix:
            file_path += extension

        try:

            Path(file_path).write_text(
                code,
                encoding="utf-8"
            )

            self.statusBar().showMessage(
                f"Code exporté : {file_path}",
                5000
            )

            QMessageBox.information(
                self,
                "Exportation réussie",
                f"Le code a été exporté vers :\n{file_path}"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur",
                str(error)
            )

    # ==========================================
    # SAUVEGARDE MANUELLE
    # ==========================================

    def backup_database(self):

        if self.has_unsaved_changes():
            QMessageBox.warning(
                self,
                "Modifications non enregistrées",
                "Enregistrez vos modifications avant "
                "de sauvegarder la base de données."
            )

            return

        filename = (
            f"CodeVault_{datetime.now():%Y%m%d_%H%M%S}.db"
        )

        default_path = str(
            get_backup_dir() / filename
        )

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Sauvegarder la base de données",
            default_path,
            "Base de données SQLite (*.db)"
        )

        if not file_path:
            return

        if not file_path.lower().endswith(".db"):
            file_path += ".db"

        try:

            backup_path = create_backup(file_path)

            QMessageBox.information(
                self,
                "Sauvegarde réussie",
                f"Base de données sauvegardée :\n\n"
                f"{backup_path}"
            )

            self.statusBar().showMessage(
                "Sauvegarde effectuée.",
                5000
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur de sauvegarde",
                str(error)
            )

    # ==========================================
    # RESTAURATION DE LA BASE
    # ==========================================

    def restore_database(self):

        if self.has_unsaved_changes():
            QMessageBox.warning(
                self,
                "Modifications non enregistrées",
                "Enregistrez vos modifications avant "
                "de restaurer une sauvegarde."
            )

            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Restaurer une sauvegarde",
            str(get_backup_dir()),
            "Base de données SQLite (*.db)"
        )

        if not file_path:
            return

        confirmation = QMessageBox.question(
            self,
            "Restaurer la base de données",
            "Cette opération remplacera votre "
            "bibliothèque actuelle.\n\n"
            "Une sauvegarde de sécurité sera créée "
            "avant la restauration.\n\n"
            "Voulez-vous continuer ?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:

            safety_backup = restore_backup(file_path)

            self.current_snippet_id = None

            self.load_categories()
            self.new_snippet(force=True)
            self.load_snippets()

            QMessageBox.information(
                self,
                "Restauration réussie",
                "Votre bibliothèque a été restaurée.\n\n"
                f"Sauvegarde de sécurité :\n{safety_backup}"
            )

            self.statusBar().showMessage(
                "Base de données restaurée.",
                5000
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur de restauration",
                str(error)
            )

    # ==========================================
    # DOSSIER DES SAUVEGARDES
    # ==========================================

    # ==========================================
    # DOSSIER DES SAUVEGARDES
    # ==========================================

    def open_backup_folder(self):

        try:

            backup_dir = get_backup_dir()

            backup_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            opened = QDesktopServices.openUrl(
                QUrl.fromLocalFile(
                    str(backup_dir.resolve())
                )
            )

            if not opened:
                raise RuntimeError(
                    "Impossible d'ouvrir le dossier."
                )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erreur",
                str(error)
            )

    def save_window_settings(self):

        if not settings.get("general/remember_geometry"):
            return

        settings.set(
            "window/geometry",
            self.saveGeometry()
        )

        settings.set(
            "window/state",
            self.saveState()
        )

        settings.set(
            "window/splitter",
            self.splitter.saveState()
        )

    def restore_window_settings(self):

        if not settings.get("general/remember_geometry"):
            return

        geometry = settings.get("window/geometry")

        if geometry is not None:
            self.restoreGeometry(geometry)

        state = settings.get("window/state")

        if state is not None:
            self.restoreState(state)

        splitter_state = settings.get("window/splitter")

        if splitter_state is not None:
            self.splitter.restoreState(splitter_state)
