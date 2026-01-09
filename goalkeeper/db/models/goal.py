"""Goal model for tracking user goals."""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING
from enum import Enum

from sqlmodel import Field, Relationship
from sqlalchemy import DateTime

from goalkeeper.db.model import Model
from goalkeeper.db.models.goal_tag import GoalTag

if TYPE_CHECKING:
    from goalkeeper.db.models.user import User
    from goalkeeper.db.models.goal_entry import GoalEntry
    from goalkeeper.db.models.tag import Tag
    from goalkeeper.db.models.milestone import Milestone


class GoalDuration(str, Enum):
    """Enum for goal duration/difficulty levels."""

    SHORT_TERM = "short_term"
    MEDIUM_TERM = "medium_term"
    LONG_TERM = "long_term"


class ChunkType(str, Enum):
    """Enum for goal chunking/milestone types."""

    NONE = "none"  # No chunking
    MONTHLY = "monthly"  # Monthly milestones
    WEEKLY = "weekly"  # Weekly milestones
    CUSTOM = "custom"  # Custom milestone configuration


class Goal(Model, table=True):
    """Goal model with target count and date range."""

    __tablename__ = "goals"

    title: str = Field(max_length=200)
    description: str | None = Field(default=None)
    start_date: datetime = Field(sa_type=DateTime(timezone=True))
    end_date: datetime = Field(sa_type=DateTime(timezone=True))
    target_count: int = Field(ge=1)  # Must be >= 1
    duration: GoalDuration = Field(default=GoalDuration.MEDIUM_TERM)

    # Chunking/Milestone configuration
    chunk_type: ChunkType = Field(default=ChunkType.NONE)
    chunk_size: int | None = Field(default=None)  # Target per chunk (e.g., 12 for monthly)
    max_days_between: int | None = Field(default=None)  # Max days between entries (frequency constraint)

    # Foreign key
    user_id: uuid.UUID = Field(foreign_key="users.id")

    # Relationships
    user: "User" = Relationship(back_populates="goals")
    entries: list["GoalEntry"] = Relationship(
        back_populates="goal", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
    tags: list["Tag"] = Relationship(
        back_populates="goals", link_model=GoalTag
    )
    milestones: list["Milestone"] = Relationship(
        back_populates="goal", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
