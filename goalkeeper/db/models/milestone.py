"""Milestone model for tracking goal chunks/checkpoints."""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship
from sqlalchemy import DateTime

from goalkeeper.db.model import Model

if TYPE_CHECKING:
    from goalkeeper.db.models.goal import Goal


class Milestone(Model, table=True):
    """Milestone model for breaking goals into smaller chunks."""

    __tablename__ = "milestones"

    title: str = Field(max_length=200)
    description: str | None = Field(default=None)
    target_count: int = Field(ge=1)  # Target for this milestone
    start_date: datetime = Field(sa_type=DateTime(timezone=True))  # Period start
    deadline: datetime = Field(sa_type=DateTime(timezone=True))  # Period end
    sequence: int = Field(default=0)  # Order of milestone (0, 1, 2, ...)

    # Foreign key
    goal_id: uuid.UUID = Field(foreign_key="goals.id")

    # Relationships
    goal: "Goal" = Relationship(back_populates="milestones")
