from difflib import unified_diff

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import Snippet, SnippetVersion


# Champs conservés dans l'historique
VERSION_FIELDS = (
    "title",
    "description",
    "code",
    "language",
    "tags",
)


# ==========================================
# CRÉATION D'UNE VERSION
# ==========================================

def create_version(session, snippet, change_note=""):

    session.flush()

    last_version = session.scalar(
        select(SnippetVersion)
        .where(
            SnippetVersion.snippet_id == snippet.id
        )
        .order_by(
            SnippetVersion.version_number.desc()
        )
        .limit(1)
    )

    data = {
        field: getattr(snippet, field)
        for field in VERSION_FIELDS
    }

    # Ne pas créer de version identique
    if last_version is not None:

        if all(
            getattr(last_version, field) == data[field]
            for field in VERSION_FIELDS
        ):
            return None

    version_number = (
        last_version.version_number + 1
        if last_version is not None
        else 1
    )

    version = SnippetVersion(
        snippet_id=snippet.id,
        version_number=version_number,
        change_note=change_note,
        **data
    )

    session.add(version)
    session.flush()

    return version


# ==========================================
# INITIALISATION DE L'HISTORIQUE
# ==========================================

def init_snippet_history():

    with SessionLocal() as session:

        snippets = session.scalars(
            select(Snippet).where(
                ~Snippet.versions.any()
            )
        ).all()

        count = 0

        for snippet in snippets:

            create_version(
                session,
                snippet,
                change_note="Version initiale"
            )

            count += 1

        session.commit()

        return count


# ==========================================
# RÉCUPÉRATION DES VERSIONS
# ==========================================

def get_versions(snippet_id):

    with SessionLocal() as session:

        query = (
            select(SnippetVersion)
            .where(
                SnippetVersion.snippet_id == snippet_id
            )
            .order_by(
                SnippetVersion.version_number.desc()
            )
        )

        return session.scalars(query).all()


def get_version(version_id):

    with SessionLocal() as session:

        return session.get(
            SnippetVersion,
            version_id
        )


# ==========================================
# COMPARAISON DE DEUX VERSIONS
# ==========================================

def compare_versions(old_version_id, new_version_id):

    with SessionLocal() as session:

        old_version = session.get(
            SnippetVersion,
            old_version_id
        )

        new_version = session.get(
            SnippetVersion,
            new_version_id
        )

        if old_version is None or new_version is None:

            raise ValueError("Version introuvable.")

        if old_version.snippet_id != new_version.snippet_id:

            raise ValueError(
                "Les versions appartiennent à des codes différents."
            )

        differences = unified_diff(
            old_version.code.splitlines(),
            new_version.code.splitlines(),
            fromfile=f"Version {old_version.version_number}",
            tofile=f"Version {new_version.version_number}",
            lineterm=""
        )

        return "\n".join(differences)


# ==========================================
# RESTAURATION D'UNE VERSION
# ==========================================

def restore_version(version_id):

    with SessionLocal() as session:

        version = session.get(
            SnippetVersion,
            version_id
        )

        if version is None:

            raise ValueError("Version introuvable.")

        snippet = session.get(
            Snippet,
            version.snippet_id
        )

        if snippet is None:

            raise ValueError("Code introuvable.")

        # Préserver l'état actuel avant restauration
        create_version(
            session,
            snippet,
            change_note="État avant restauration"
        )

        # Restaurer les champs historisés
        for field in VERSION_FIELDS:

            setattr(
                snippet,
                field,
                getattr(version, field)
            )

        create_version(
            session,
            snippet,
            change_note=(
                f"Restauration de la version "
                f"{version.version_number}"
            )
        )

        session.commit()

        return snippet.id
