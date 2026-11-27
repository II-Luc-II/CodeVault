import sqlite3
import re

from contextlib import closing
from datetime import datetime
from pathlib import Path

from database.connection import DATABASE_PATH, engine
from services.settings_service import settings


# Dossier de sauvegarde par défaut
BACKUP_DIR = DATABASE_PATH.parent / "backups"

MAX_BACKUPS = 10

# ==========================================
# CONFIGURATION DES SAUVEGARDES
# ==========================================

def get_backup_dir():

    custom_directory = settings.get("backup/directory")

    if custom_directory and custom_directory.strip():

        return Path(
            custom_directory.strip()
        ).expanduser().resolve()

    return BACKUP_DIR.resolve()


def get_max_backups():

    value = settings.get("backup/max_backups")

    try:
        return max(1, min(100, int(value)))

    except (TypeError, ValueError):
        return MAX_BACKUPS

# ==========================================
# SAUVEGARDE SQLITE
# ==========================================

def create_backup(file_path=None):

    automatic = file_path is None

    if automatic:

        filename = (
            f"codevault_{datetime.now():%Y%m%d_%H%M%S_%f}.db"
        )

        file_path = get_backup_dir() / filename

    destination = Path(file_path).resolve()
    source = DATABASE_PATH.resolve()

    if source == destination:
        raise ValueError(
            "Impossible de sauvegarder la base sur elle-même."
        )

    if not source.is_file():
        raise FileNotFoundError(
            "Base de données introuvable."
        )

    if destination.exists() and source.samefile(destination):
        raise ValueError(
            "La destination correspond à la base active."
        )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with closing(
        sqlite3.connect(
            source.as_uri() + "?mode=ro",
            uri=True
        )
    ) as source_db:

        with closing(
            sqlite3.connect(destination)
        ) as backup_db:

            source_db.backup(backup_db)

    # Vérifier la sauvegarde avant la rotation
    validate_backup(destination)

    if automatic:
        clean_old_backups()

    return destination

# ==========================================
# LISTE DES SAUVEGARDES AUTOMATIQUES
# ==========================================

def get_backups():

    backup_dir = get_backup_dir()

    if not backup_dir.exists():
        return []

    pattern = re.compile(
        r"codevault_\d{8}_\d{6}_\d{6}\.db"
    )

    backups = [
        path
        for path in backup_dir.iterdir()
        if path.is_file()
        and not path.is_symlink()
        and pattern.fullmatch(path.name)
        and not path.samefile(DATABASE_PATH)
    ]

    return sorted(
        backups,
        key=lambda path: path.name,
        reverse=True
    )

# ==========================================
# ROTATION DES SAUVEGARDES
# ==========================================

def clean_old_backups():

    backups = get_backups()

    max_backups = get_max_backups()

    for backup in backups[max_backups:]:

        backup.unlink()

# ==========================================
# VALIDATION D'UNE SAUVEGARDE
# ==========================================

def validate_backup(file_path):

    path = Path(file_path).resolve()

    if not path.is_file():
        raise FileNotFoundError(
            "Sauvegarde introuvable."
        )

    with closing(
        sqlite3.connect(
            path.as_uri() + "?mode=ro",
            uri=True
        )
    ) as connection:

        result = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()

        if not result or result[0] != "ok":
            raise ValueError(
                "La sauvegarde est corrompue."
            )

        tables = {
            row[0]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                """
            )
        }

        if not {"categories", "snippets"}.issubset(tables):

            raise ValueError(
                "Ce fichier n'est pas une base CodeVault."
            )

        category_columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(categories)"
            )
        }

        snippet_columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(snippets)"
            )
        }

        required_categories = {
            "id", "name", "description",
            "created_at", "parent_id"
        }

        required_snippets = {
            "id", "title", "description",
            "code", "language", "tags",
            "is_favorite", "category_id",
            "created_at", "updated_at"
        }

        if not required_categories.issubset(category_columns):
            raise ValueError(
                "Structure des catégories incompatible."
            )

        if not required_snippets.issubset(snippet_columns):
            raise ValueError(
                "Structure des codes incompatible."
            )

    return True


# ==========================================
# RESTAURATION SQLITE
# ==========================================

def restore_backup(file_path):

    source = Path(file_path).resolve()
    destination = DATABASE_PATH.resolve()

    if source == destination:
        raise ValueError(
            "Ce fichier est déjà la base active."
        )

    if source.exists() and destination.exists():
        if source.samefile(destination):
            raise ValueError(
                "Ce fichier correspond à la base active."
            )

    validate_backup(source)

    # Dossier configuré dans les préférences
    backup_dir = get_backup_dir()

    backup_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # Sauvegarde de sécurité avant restauration
    safety_path = backup_dir / (
        f"securite_{datetime.now():%Y%m%d_%H%M%S_%f}.db"
    )

    safety_backup = create_backup(safety_path)

    # Fermer les connexions SQLAlchemy inutilisées
    engine.dispose()

    try:

        with closing(
            sqlite3.connect(
                source.as_uri() + "?mode=ro",
                uri=True
            )
        ) as source_db:

            with closing(
                sqlite3.connect(DATABASE_PATH)
            ) as destination_db:

                source_db.backup(destination_db)

    finally:

        engine.dispose()

    return safety_backup