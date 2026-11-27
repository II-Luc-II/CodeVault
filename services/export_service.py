import json

from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import Category, Snippet


# ==========================================
# EXPORTATION JSON
# ==========================================

def export_library(file_path):

    with SessionLocal() as session:

        categories = session.scalars(
            select(Category).order_by(Category.id)
        ).all()

        snippets = session.scalars(
            select(Snippet).order_by(Snippet.id)
        ).all()

        data = {
            "application": "CodeVault",
            "version": 1,
            "exported_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "categories": [
                {
                    "id": category.id,
                    "name": category.name,
                    "description": category.description,
                    "parent_id": category.parent_id,
                }
                for category in categories
            ],

            "snippets": [
                {
                    "id": snippet.id,
                    "title": snippet.title,
                    "description": snippet.description,
                    "code": snippet.code,
                    "language": snippet.language,
                    "tags": snippet.tags,
                    "is_favorite": snippet.is_favorite,
                    "category_id": snippet.category_id,
                }
                for snippet in snippets
            ],
        }

        Path(file_path).write_text(
            json.dumps(
                data,
                ensure_ascii=False,
                indent=4
            ),
            encoding="utf-8"
        )

        return len(snippets)


# ==========================================
# IMPORTATION JSON
# ==========================================

def import_library(file_path):

    data = json.loads(
        Path(file_path).read_text(encoding="utf-8")
    )

    if not isinstance(data, dict):
        raise ValueError("Format JSON invalide.")

    if data.get("application") != "CodeVault":
        raise ValueError(
            "Ce fichier n'est pas une bibliothèque CodeVault."
        )

    if data.get("version") != 1:
        raise ValueError(
            "Version du fichier non compatible."
        )

    categories = data.get("categories", [])
    snippets = data.get("snippets", [])

    if not isinstance(categories, list):
        raise ValueError("Liste des catégories invalide.")

    if not isinstance(snippets, list):
        raise ValueError("Liste des codes invalide.")

    imported_count = 0
    skipped_count = 0
    category_map = {}

    with SessionLocal() as session:

        # Importer les catégories dans le bon ordre
        pending = list(categories)

        while pending:

            progress = False

            for item in pending[:]:

                old_id = item["id"]
                old_parent_id = item.get("parent_id")

                if (
                    old_parent_id is not None
                    and old_parent_id not in category_map
                ):
                    continue

                parent_id = category_map.get(
                    old_parent_id
                )

                category = session.scalar(
                    select(Category).where(
                        Category.name == item["name"]
                    )
                )

                if category is None:

                    category = Category(
                        name=item["name"],
                        description=item.get(
                            "description", ""
                        ),
                        parent_id=parent_id
                    )

                    session.add(category)
                    session.flush()

                category_map[old_id] = category.id

                pending.remove(item)
                progress = True

            if not progress:
                raise ValueError(
                    "Arborescence des catégories invalide."
                )

        # Importer les codes
        for item in snippets:

            title = item["title"]
            code = item["code"]

            category_id = category_map.get(
                item.get("category_id")
            )

            language = item.get("language", "Python")

            # Détection des doublons
            existing = session.scalar(
                select(Snippet).where(
                    Snippet.title == title,
                    Snippet.code == code,
                    Snippet.category_id == category_id,
                    Snippet.language == language
                )
            )

            if existing is not None:

                skipped_count += 1
                continue

            snippet = Snippet(
                title=title,
                description=item.get("description", ""),
                code=code,
                language=language,
                tags=item.get("tags", ""),
                is_favorite=item.get("is_favorite", False),
                category_id=category_id
            )

            session.add(snippet)
            session.flush()

            imported_count += 1

        session.commit()

    return {
        "imported": imported_count,
        "skipped": skipped_count,
    }