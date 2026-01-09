"""Utility functions for milestone generation and management."""

from datetime import datetime, timedelta
from calendar import monthrange

from goalkeeper.db.models.goal import Goal, ChunkType
from goalkeeper.db.models.milestone import Milestone


def generate_milestones(goal: Goal) -> list[Milestone]:
    """Generate milestones based on goal configuration.

    Args:
        goal: Goal instance with chunking configuration

    Returns:
        List of Milestone instances (not yet saved to database)
    """
    if goal.chunk_type == ChunkType.NONE:
        return []

    milestones = []

    if goal.chunk_type == ChunkType.MONTHLY:
        milestones = _generate_monthly_milestones(goal)
    elif goal.chunk_type == ChunkType.WEEKLY:
        milestones = _generate_weekly_milestones(goal)

    return milestones


def _generate_monthly_milestones(goal: Goal) -> list[Milestone]:
    """Generate monthly milestones for a goal.

    Args:
        goal: Goal instance

    Returns:
        List of monthly milestone instances
    """
    milestones = []
    current_date = goal.start_date
    sequence = 0
    chunk_size = goal.chunk_size or _calculate_monthly_target(goal)

    while current_date < goal.end_date:
        # Period starts at current_date
        period_start = current_date

        # Calculate last day of current month
        year = current_date.year
        month = current_date.month
        last_day = monthrange(year, month)[1]
        month_end = current_date.replace(day=last_day, hour=23, minute=59, second=59)

        # Don't exceed goal end date
        deadline = min(month_end, goal.end_date)

        # Create milestone
        month_name = current_date.strftime("%B %Y")
        milestone = Milestone(
            title=f"{month_name}",
            description=f"Complete {chunk_size} during {month_name}",
            target_count=chunk_size,
            start_date=period_start,
            deadline=deadline,
            sequence=sequence,
            goal_id=goal.id,
        )
        milestones.append(milestone)

        # Move to next month (handles year transitions)
        if month == 12:
            current_date = current_date.replace(year=year + 1, month=1, day=1)
        else:
            current_date = current_date.replace(month=month + 1, day=1)
        sequence += 1

    return milestones


def _generate_weekly_milestones(goal: Goal) -> list[Milestone]:
    """Generate weekly milestones for a goal.

    Args:
        goal: Goal instance

    Returns:
        List of weekly milestone instances
    """
    milestones = []
    current_date = goal.start_date
    sequence = 0
    chunk_size = goal.chunk_size or _calculate_weekly_target(goal)

    while current_date < goal.end_date:
        # Period starts at current_date
        period_start = current_date

        # Calculate end of week (Sunday) or goal end date
        days_until_sunday = (6 - current_date.weekday()) % 7
        week_end = (current_date + timedelta(days=days_until_sunday)).replace(
            hour=23, minute=59, second=59
        )

        # Don't exceed goal end date
        deadline = min(week_end, goal.end_date)

        # Create milestone
        week_start_str = current_date.strftime("%b %d")
        week_end_str = deadline.strftime("%b %d, %Y")
        milestone = Milestone(
            title=f"Week {sequence + 1}",
            description=f"Complete {chunk_size} from {week_start_str} to {week_end_str}",
            target_count=chunk_size,
            start_date=period_start,
            deadline=deadline,
            sequence=sequence,
            goal_id=goal.id,
        )
        milestones.append(milestone)

        # Move to next week
        current_date = week_end + timedelta(days=1)
        sequence += 1

    return milestones


def _calculate_monthly_target(goal: Goal) -> int:
    """Calculate monthly target based on total goal.

    Args:
        goal: Goal instance

    Returns:
        Suggested monthly target count
    """
    # Calculate number of months
    months = (goal.end_date.year - goal.start_date.year) * 12 + (
        goal.end_date.month - goal.start_date.month
    )
    if months == 0:
        months = 1

    # Divide target evenly across months
    return max(1, goal.target_count // months)


def _calculate_weekly_target(goal: Goal) -> int:
    """Calculate weekly target based on total goal.

    Args:
        goal: Goal instance

    Returns:
        Suggested weekly target count
    """
    # Calculate number of weeks
    days_diff = (goal.end_date - goal.start_date).days
    weeks = max(1, days_diff // 7)

    # Divide target evenly across weeks
    return max(1, goal.target_count // weeks)


def calculate_milestone_progress(milestone: Milestone, entry_count: int) -> dict:
    """Calculate progress for a milestone.

    Args:
        milestone: Milestone instance
        entry_count: Number of entries completed for this milestone

    Returns:
        Dictionary with progress information
    """
    progress_percentage = (entry_count / milestone.target_count * 100) if milestone.target_count > 0 else 0
    is_completed = entry_count >= milestone.target_count
    is_overdue = datetime.now() > milestone.deadline and not is_completed

    return {
        "current_count": entry_count,
        "target_count": milestone.target_count,
        "progress_percentage": min(progress_percentage, 100.0),
        "is_completed": is_completed,
        "is_overdue": is_overdue,
    }
