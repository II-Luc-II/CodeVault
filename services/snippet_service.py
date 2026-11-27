from sqlalchemy import select, or_

from database.connection import SessionLocal
from database.models import Snippet

from services.history_service import create_version


# ==========================================
# LISTE DES CODES
# ==========================================

def get_snippets(category_id=None, search="", favorites=False):

    with SessionLocal() as session:

        query = select(Snippet)

        if category_id is not None:

            query = query.where(
                Snippet.category_id == category_id
            )

        if favorites:

            query = query.where(
                Snippet.is_favorite.is_(True)
            )

        if search:

            query = query.where(
                or_(
                    Snippet.title.icontains(
                        search, autoescape=True
                    ),
                    Snippet.description.icontains(
                        search, autoescape=True
                    ),
                    Snippet.code.icontains(
                        search, autoescape=True
                    ),
                    Snippet.tags.icontains(
                        search, autoescape=True
                    ),
                )
            )

        query = query.order_by(
            Snippet.updated_at.desc()
        )

        return session.scalars(query).all()


# ==========================================
# RÉCUPÉRATION D'UN CODE
# ==========================================

def get_snippet(snippet_id):

    with SessionLocal() as session:

        return session.get(Snippet, snippet_id)


# ==========================================
# ENREGISTREMENT D'UN CODE
# ==========================================

def save_snippet(data, snippet_id=None):

    with SessionLocal() as session:

        is_new = snippet_id is None

        if not is_new:

            snippet = session.get(
                Snippet,
                snippet_id
            )

            if snippet is None:

                raise ValueError("Snippet introuvable.")

            # Préserver l'état précédent
            create_version(
                session,
                snippet,
                change_note="État précédent"
            )

        else:

            snippet = Snippet()

        # Mise à jour des champs autorisés
        allowed_fields = (
            "title",
            "description",
            "code",
            "language",
            "tags",
            "category_id",
            "is_favorite",
        )

        for key, value in data.items():

            if key in allowed_fields:

                setattr(snippet, key, value)

        session.add(snippet)
        session.flush()

        # Création de la nouvelle version
        create_version(
            session,
            snippet,
            change_note=(
                "Création du code"
                if is_new
                else "Modification du code"
            )
        )

        # Enregistrement du code et de sa version
        # dans une même transaction
        session.commit()

        return snippet.id


# ==========================================
# SUPPRESSION D'UN CODE
# ==========================================

def delete_snippet(snippet_id):

    with SessionLocal() as session:

        snippet = session.get(
            Snippet,
            snippet_id
        )

        if snippet is not None:

            session.delete(snippet)
            session.commit()