"""GoalEntry model for tracking individual goal completions."""

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship
from sqlalchemy import DateTime

from goalkeeper.db.model import Model

if TYPE_CHECKING:
    from goalkeeper.db.models.goal import Goal


class GoalEntry(Model, table=True):
    """Individual completion entry for a goal."""

    __tablename__ = "goal_entries"

    note: str | None = Field(default=None)  # Optional note for this completion
    completed_at: datetime = Field(
        default_factory=lambda: datetime.now(tz=timezone.utc),
        sa_type=DateTime(timezone=True),
    )

    # Foreign key
    goal_id: uuid.UUID = Field(foreign_key="goals.id")

    # Relationships
    goal: "Goal" = Relationship(back_populates="entries")
