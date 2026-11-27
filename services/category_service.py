from sqlalchemy import select

from database.connection import SessionLocal
from database.models import Category, Snippet


DEFAULT_CATEGORIES = [
    "Python",
    "Django",
    "JavaScript",
    "HTML",
    "CSS",
    "Bootstrap",
    "SQL",
    "Git",
    "Nginx",
    "Linux",
    "Autres",
]


def init_categories():

    with SessionLocal() as session:

        existing = session.scalar(
            select(Category.id).limit(1)
        )

        if existing is not None:
            return

        for name in DEFAULT_CATEGORIES:

            session.add(Category(name=name))

        session.commit()


def get_categories():

    with SessionLocal() as session:

        return session.scalars(
            select(Category).order_by(Category.name)
        ).all()


def create_category(name, parent_id=None):

    name = name.strip()

    if not name:
        raise ValueError("Le nom est obligatoire.")

    with SessionLocal() as session:

        existing = session.scalar(
            select(Category).where(Category.name == name)
        )

        if existing:
            raise ValueError("Cette catégorie existe déjà.")

        category = Category(
            name=name,
            parent_id=parent_id
        )

        session.add(category)
        session.commit()

        return category.id


def rename_category(category_id, name):

    name = name.strip()

    if not name:
        raise ValueError("Le nom est obligatoire.")

    with SessionLocal() as session:

        category = session.get(Category, category_id)

        if category is None:
            raise ValueError("Catégorie introuvable.")

        existing = session.scalar(
            select(Category).where(
                Category.name == name,
                Category.id != category_id
            )
        )

        if existing:
            raise ValueError("Ce nom est déjà utilisé.")

        category.name = name

        session.commit()


def delete_category(category_id):

    with SessionLocal() as session:

        category = session.get(Category, category_id)

        if category is None:
            return

        parent = category.parent

        # Déplacer les codes vers la catégorie parente
        for snippet in list(category.snippets):

            snippet.category = parent

        # Déplacer les sous-catégories vers le parent
        for child in list(category.children):

            child.parent = parent

        # Enregistrer les nouvelles relations
        session.flush()

        # Supprimer uniquement la catégorie
        session.delete(category)

        session.commit()