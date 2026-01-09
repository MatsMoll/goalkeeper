"""AuthToken model for bearer token authentication."""

import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship
from sqlalchemy import DateTime

from goalkeeper.db.model import Model

if TYPE_CHECKING:
    from goalkeeper.db.models.user import User


class AuthToken(Model, table=True):
    """Bearer token for user authentication."""

    __tablename__ = "auth_tokens"

    token: str = Field(
        unique=True, index=True, default_factory=lambda: secrets.token_urlsafe(32)
    )
    user_id: uuid.UUID = Field(foreign_key="users.id")
    expires_at: datetime = Field(
        default_factory=lambda: datetime.now(tz=timezone.utc) + timedelta(days=30),
        sa_type=DateTime(timezone=True),
    )

    # Relationships
    user: "User" = Relationship(back_populates="auth_tokens")
