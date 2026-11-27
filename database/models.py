from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)

from sqlalchemy.orm import relationship

from database.connection import Base


def utc_now():
    return datetime.now(timezone.utc)


# ==========================================
# CATÉGORIES
# ==========================================

class Category(Base):

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)

    name = Column(
        String(100),
        unique=True,
        nullable=False
    )

    description = Column(
        Text,
        default=""
    )

    created_at = Column(
        DateTime,
        default=utc_now
    )

    # Catégorie parente
    parent_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=True
    )

    # Relation vers le parent
    parent = relationship(
        "Category",
        remote_side=[id],
        back_populates="children"
    )

    # Sous-catégories
    children = relationship(
        "Category",
        back_populates="parent"
    )

    # Codes associés
    snippets = relationship(
        "Snippet",
        back_populates="category"
    )


# ==========================================
# MORCEAUX DE CODE
# ==========================================

class Snippet(Base):

    __tablename__ = "snippets"

    id = Column(Integer, primary_key=True)

    title = Column(
        String(200),
        nullable=False
    )

    description = Column(
        Text,
        default=""
    )

    code = Column(
        Text,
        nullable=False
    )

    language = Column(
        String(50),
        default="python"
    )

    tags = Column(
        String(500),
        default=""
    )

    is_favorite = Column(
        Boolean,
        default=False
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=True
    )

    category = relationship(
        "Category",
        back_populates="snippets"
    )

    created_at = Column(
        DateTime,
        default=utc_now
    )

    updated_at = Column(
        DateTime,
        default=utc_now,
        onupdate=utc_now
    )

    # Historique des versions
    versions = relationship(
        "SnippetVersion",
        back_populates="snippet",
        cascade="all, delete-orphan",
        order_by="SnippetVersion.version_number.desc()"
    )

    def __str__(self):
        return self.title


# ==========================================
# HISTORIQUE DES VERSIONS
# ==========================================

class SnippetVersion(Base):

    __tablename__ = "snippet_versions"

    __table_args__ = (
        UniqueConstraint(
            "snippet_id",
            "version_number",
            name="uq_snippet_version"
        ),
    )

    id = Column(
        Integer,
        primary_key=True
    )

    snippet_id = Column(
        Integer,
        ForeignKey("snippets.id"),
        nullable=False,
        index=True
    )

    version_number = Column(
        Integer,
        nullable=False
    )

    title = Column(
        String(200),
        nullable=False
    )

    description = Column(
        Text,
        default=""
    )

    code = Column(
        Text,
        nullable=False
    )

    language = Column(
        String(50),
        default="python"
    )

    tags = Column(
        String(500),
        default=""
    )

    change_note = Column(
        Text,
        default=""
    )

    created_at = Column(
        DateTime,
        default=utc_now,
        nullable=False
    )

    # Relation vers le code original
    snippet = relationship(
        "Snippet",
        back_populates="versions"
    )

    def __str__(self):
        return f"{self.title} — Version {self.version_number}"