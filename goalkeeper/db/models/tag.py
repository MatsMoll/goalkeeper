"""Tag model for categorizing goals."""

import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from goalkeeper.db.model import Model
from goalkeeper.db.models.goal_tag import GoalTag

if TYPE_CHECKING:
    from goalkeeper.db.models.goal import Goal
    from goalkeeper.db.models.user import User


class Tag(Model, table=True):
    """Tag model for categorizing goals."""

    __tablename__ = "tags"

    name: str = Field(max_length=50, unique=True, index=True)
    color: str | None = Field(default=None, max_length=20)  # Optional color code for UI

    # Foreign key
    user_id: uuid.UUID = Field(foreign_key="users.id")

    # Relationships
    user: "User" = Relationship(back_populates="tags")
    goals: list["Goal"] = Relationship(back_populates="tags", link_model=GoalTag)
