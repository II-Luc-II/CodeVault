from pathlib import Path
import sqlite3

from PySide6.QtCore import QStandardPaths

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


BASE_DIR = Path(__file__).resolve().parent.parent


# ==========================================
# DOSSIER DES DONNÉES
# ==========================================

DATA_DIR = Path(
    QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.GenericDataLocation
    )
) / "CodeVault"

DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATA_DIR / "snippets.db"


# ==========================================
# MIGRATION DE L'ANCIENNE BASE
# ==========================================

OLD_DATABASE_PATH = BASE_DIR / "data" / "snippets.db"

if OLD_DATABASE_PATH.exists() and not DATABASE_PATH.exists():

    with sqlite3.connect(OLD_DATABASE_PATH) as source:
        with sqlite3.connect(DATABASE_PATH) as destination:
            source.backup(destination)

    print(f"Base de données transférée : {DATABASE_PATH}")


# ==========================================
# CONNEXION SQLALCHEMY
# ==========================================

DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    DATABASE_URL,
    echo=False,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)

Base = declarative_base()


# ==========================================
# INITIALISATION
# ==========================================

def init_db():

    from database import models

    Base.metadata.create_all(bind=engine)