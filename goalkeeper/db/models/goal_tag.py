"""GoalTag link model for many-to-many relationship between Goals and Tags."""

import uuid

from sqlmodel import Field, SQLModel


class GoalTag(SQLModel, table=True):
    """Link table for many-to-many relationship between goals and tags."""

    __tablename__ = "goal_tags"

    goal_id: uuid.UUID = Field(foreign_key="goals.id", primary_key=True)
    tag_id: uuid.UUID = Field(foreign_key="tags.id", primary_key=True)
