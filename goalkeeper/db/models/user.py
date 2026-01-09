"""User model for authentication and user management."""

from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from goalkeeper.db.model import Model

if TYPE_CHECKING:
    from goalkeeper.db.models.auth_token import AuthToken
    from goalkeeper.db.models.goal import Goal
    from goalkeeper.db.models.tag import Tag


class User(Model, table=True):
    """User model with authentication credentials."""

    __tablename__ = "users"

    email: str = Field(unique=True, index=True)
    username: str = Field(unique=True, index=True)
    hashed_password: str

    # Relationships
    goals: list["Goal"] = Relationship(back_populates="user")
    auth_tokens: list["AuthToken"] = Relationship(back_populates="user")
    tags: list["Tag"] = Relationship(back_populates="user")
