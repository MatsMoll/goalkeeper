"""Goal-related Pydantic schemas for API."""

import uuid
from datetime import datetime

from pydantic import BaseModel

from goalkeeper.db.models.goal import GoalDuration, ChunkType


# Request Schemas
class GoalCreate(BaseModel):
    """Request model for creating a goal."""

    title: str
    description: str | None = None
    start_date: datetime
    end_date: datetime
    target_count: int
    duration: GoalDuration = GoalDuration.MEDIUM_TERM
    tags: str = ""  # Comma-separated tag names
    chunk_type: ChunkType = ChunkType.NONE
    chunk_size: int | None = None
    max_days_between: int | None = None


class GoalEntryCreate(BaseModel):
    """Request model for creating a goal entry."""

    note: str | None = None


# Response Schemas
class TagResponse(BaseModel):
    """Response model for a tag."""

    id: uuid.UUID
    name: str
    color: str | None

    class Config:
        from_attributes = True


class MilestoneResponse(BaseModel):
    """Response model for a milestone."""

    id: uuid.UUID
    title: str
    description: str | None
    target_count: int
    start_date: datetime
    deadline: datetime
    sequence: int
    goal_id: uuid.UUID
    # Progress fields (calculated)
    current_count: int = 0
    progress_percentage: float = 0.0
    is_completed: bool = False
    is_overdue: bool = False
    is_active: bool = False  # Currently active milestone

    class Config:
        from_attributes = True


class GoalEntryResponse(BaseModel):
    """Response model for a single goal entry."""

    id: uuid.UUID
    note: str | None
    completed_at: datetime
    goal_id: uuid.UUID

    class Config:
        from_attributes = True


class GoalResponse(BaseModel):
    """Response model for a goal with computed progress."""

    id: uuid.UUID
    title: str
    description: str | None
    start_date: datetime
    end_date: datetime
    target_count: int
    duration: GoalDuration
    chunk_type: ChunkType
    chunk_size: int | None
    max_days_between: int | None
    user_id: uuid.UUID
    current_count: int = 0  # Number of entries logged so far
    progress_percentage: float = 0.0  # Calculated progress (0-100)
    is_completed: bool = False  # Whether goal is completed
    tags: list[TagResponse] = []
    milestones: list[MilestoneResponse] = []
    # Frequency constraint
    max_gap_days: int | None = None  # Actual max gap between entries
    frequency_met: bool = True  # Whether frequency constraint is met

    class Config:
        from_attributes = True

    @classmethod
    def from_goal(cls, goal, entries: list, milestones: list = None):
        """Create response from a Goal model and its entries.

        Args:
            goal: Goal model instance
            entries: List of GoalEntry instances
            milestones: Optional list of Milestone instances with progress

        Returns:
            GoalResponse with calculated progress
        """
        current_count = len(entries)
        progress_percentage = (
            (current_count / goal.target_count * 100) if goal.target_count > 0 else 0
        )
        is_completed = current_count >= goal.target_count

        milestone_responses = []
        if milestones:
            milestone_responses = [
                MilestoneResponse.model_validate(m) for m in milestones
            ]

        # Calculate frequency constraint
        max_gap_days = None
        frequency_met = True
        if entries and goal.max_days_between:
            # Sort entries by date
            sorted_entries = sorted(entries, key=lambda e: e.completed_at)
            max_gap = 0
            for i in range(1, len(sorted_entries)):
                gap = (sorted_entries[i].completed_at - sorted_entries[i-1].completed_at).days
                max_gap = max(max_gap, gap)
            max_gap_days = max_gap
            frequency_met = max_gap <= goal.max_days_between

        return cls(
            id=goal.id,
            title=goal.title,
            description=goal.description,
            start_date=goal.start_date,
            end_date=goal.end_date,
            target_count=goal.target_count,
            duration=goal.duration,
            chunk_type=goal.chunk_type,
            chunk_size=goal.chunk_size,
            max_days_between=goal.max_days_between,
            user_id=goal.user_id,
            current_count=current_count,
            progress_percentage=min(progress_percentage, 100.0),  # Cap at 100%
            is_completed=is_completed,
            tags=[TagResponse.model_validate(tag) for tag in goal.tags],
            milestones=milestone_responses,
            max_gap_days=max_gap_days,
            frequency_met=frequency_met,
        )
