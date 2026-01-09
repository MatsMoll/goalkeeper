"""Goal-related API endpoints."""

import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, HTTPException, Request, status, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import select
from sqlalchemy.orm import selectinload

from goalkeeper.auth.dependencies import CurrentUser
from goalkeeper.db.model import SessionDep
from goalkeeper.db.models.goal import Goal, ChunkType
from goalkeeper.db.models.goal_entry import GoalEntry
from goalkeeper.db.models.tag import Tag, GoalTag
from goalkeeper.db.models.milestone import Milestone
from goalkeeper.schemas.goals import (
    GoalCreate,
    GoalEntryCreate,
    GoalEntryResponse,
    GoalResponse,
    TagResponse,
)
from goalkeeper.utils.rendering import render_template
from goalkeeper.utils.milestones import generate_milestones
from goalkeeper.pages.goal_pages import (
    goals_list_template,
    goal_detail_template,
    goal_create_template,
)

router = APIRouter(prefix="/goals", tags=["goals"])


# Helper function to get goal with entries
async def _get_goal_with_entries(
    goal_id: uuid.UUID, user_id: uuid.UUID, session: SessionDep
) -> tuple[Goal, list[GoalEntry]]:
    """Get a goal and its entries, verifying user ownership."""
    result = await session.exec(
        select(Goal)
        .where(Goal.id == goal_id)
        .options(selectinload(Goal.tags))
    )
    goal = result.first()
    if not goal or goal.user_id != user_id:
        raise HTTPException(status_code=404, detail="Goal not found")

    # Get entries
    entry_result = await session.exec(
        select(GoalEntry)
        .where(GoalEntry.goal_id == goal.id)
        .where(GoalEntry.deleted_at.is_(None))
        .order_by(GoalEntry.completed_at.desc())
    )
    entries = list(entry_result.all())

    return goal, entries


# Endpoints
@router.get("/new", response_class=HTMLResponse)
async def get_goal_form(current_user: CurrentUser, session: SessionDep):
    """Render the goal creation form."""
    # Fetch user's tags
    result = await session.exec(
        select(Tag)
        .where(Tag.user_id == current_user.id)
        .where(Tag.deleted_at.is_(None))
    )
    tags = list(result.all())
    return HTMLResponse(content=goal_create_template(current_user, tags).render())


@router.post("/", response_model=GoalResponse, status_code=status.HTTP_201_CREATED)
async def create_goal(
    request: Request,
    current_user: CurrentUser,
    session: SessionDep,
    title: Annotated[str, Form()],
    description: Annotated[str | None, Form()] = None,
    start_date: Annotated[datetime, Form()] = None,
    end_date: Annotated[datetime, Form()] = None,
    target_count: Annotated[int, Form()] = 1,
    duration: Annotated[str, Form()] = "medium_term",
    tags: Annotated[str, Form()] = "",
    chunk_type: Annotated[str, Form()] = "none",
    chunk_size: Annotated[int | None, Form()] = None,
    max_days_between: Annotated[int | None, Form()] = None,
):
    """Create a new goal."""
    if target_count < 1:
        raise HTTPException(
            status_code=400, detail="target_count must be at least 1"
        )
    if end_date <= start_date:
        raise HTTPException(
            status_code=400, detail="end_date must be after start_date"
        )

    goal = Goal(
        title=title,
        description=description,
        start_date=start_date,
        end_date=end_date,
        target_count=target_count,
        duration=duration,
        chunk_type=chunk_type,
        chunk_size=chunk_size,
        max_days_between=max_days_between,
        user_id=current_user.id,
    )
    await goal.insert(session)

    # Process tags if provided
    if tags and tags.strip():
        # Split by comma and clean up tag names
        tag_names = [name.strip() for name in tags.split(",") if name.strip()]

        for tag_name in tag_names:
            # Check if tag exists for this user
            result = await session.exec(
                select(Tag)
                .where(Tag.name == tag_name)
                .where(Tag.user_id == current_user.id)
                .where(Tag.deleted_at.is_(None))
            )
            existing_tag = result.first()

            if existing_tag:
                # Use existing tag
                link = GoalTag(goal_id=goal.id, tag_id=existing_tag.id)
                session.add(link)
            else:
                # Create new tag
                new_tag = Tag(name=tag_name, user_id=current_user.id)
                await new_tag.insert(session)
                link = GoalTag(goal_id=goal.id, tag_id=new_tag.id)
                session.add(link)

        await session.commit()

    # Generate milestones if chunking is enabled
    if goal.chunk_type != ChunkType.NONE:
        milestones = generate_milestones(goal)
        for milestone in milestones:
            await milestone.insert(session)
        await session.commit()

    return RedirectResponse("/goals", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/", response_model=list[GoalResponse])
@render_template(goals_list_template)
async def list_goals(request: Request, current_user: CurrentUser, session: SessionDep):
    """List all goals for the current user."""
    result = await session.exec(
        select(Goal)
        .where(Goal.user_id == current_user.id)
        .where(Goal.deleted_at.is_(None))
        .options(selectinload(Goal.tags))
    )
    goals = result.all()

    # Fetch entry counts for all goals
    response: list[GoalResponse] = []
    for goal in goals:
        entry_result = await session.exec(
            select(GoalEntry)
            .where(GoalEntry.goal_id == goal.id)
            .where(GoalEntry.deleted_at.is_(None))
        )
        entries = entry_result.all()
        response.append(GoalResponse.from_goal(goal, list(entries)))

    return response


@router.get("/{goal_id}", response_model=dict)
@render_template(lambda data, user: goal_detail_template(data, user))
async def get_goal(
    goal_id: uuid.UUID, request: Request, current_user: CurrentUser, session: SessionDep
):
    """Get a specific goal with its entry history and milestones."""
    goal, entries = await _get_goal_with_entries(goal_id, current_user.id, session)

    # Fetch milestones with progress calculation
    milestone_result = await session.exec(
        select(Milestone)
        .where(Milestone.goal_id == goal.id)
        .where(Milestone.deleted_at.is_(None))
        .order_by(Milestone.sequence)
    )
    milestones = list(milestone_result.all())

    # Calculate progress for each milestone
    from goalkeeper.schemas.goals import MilestoneResponse
    now = datetime.now(tz=timezone.utc)
    milestone_responses = []

    for milestone in milestones:
        # Count entries WITHIN this milestone's period (start_date to deadline)
        entries_for_milestone = [
            e for e in entries
            if milestone.start_date <= e.completed_at <= milestone.deadline
        ]
        current_count = len(entries_for_milestone)
        progress_percentage = (
            (current_count / milestone.target_count * 100) if milestone.target_count > 0 else 0
        )
        is_completed = current_count >= milestone.target_count
        is_overdue = now > milestone.deadline and not is_completed
        # Milestone is active if current date is within its period
        is_active = milestone.start_date <= now <= milestone.deadline

        milestone_response = MilestoneResponse(
            id=milestone.id,
            title=milestone.title,
            description=milestone.description,
            target_count=milestone.target_count,
            start_date=milestone.start_date,
            deadline=milestone.deadline,
            sequence=milestone.sequence,
            goal_id=milestone.goal_id,
            current_count=current_count,
            progress_percentage=min(progress_percentage, 100.0),
            is_completed=is_completed,
            is_overdue=is_overdue,
            is_active=is_active,
        )
        milestone_responses.append(milestone_response)

    goal_response = GoalResponse.from_goal(goal, entries, milestone_responses)
    entry_responses = [
        GoalEntryResponse(
            id=entry.id,
            note=entry.note,
            completed_at=entry.completed_at,
            goal_id=entry.goal_id,
        )
        for entry in entries
    ]

    return {"goal": goal_response, "entries": entry_responses}


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(
    goal_id: uuid.UUID, current_user: CurrentUser, session: SessionDep
):
    """Delete a goal (soft delete)."""
    goal = await Goal.get(goal_id, session)
    if not goal or goal.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Goal not found")

    await goal.delete(session, is_soft=True)


@router.post("/{goal_id}/entries")
async def log_progress(
    goal_id: uuid.UUID,
    data: Annotated[GoalEntryCreate, Form()],
    current_user: CurrentUser,
    session: SessionDep,
):
    """Log progress on a goal by creating a new entry."""
    goal = await Goal.get(goal_id, session)
    if not goal or goal.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Goal not found")

    entry = GoalEntry(goal_id=goal.id, note=data.note)
    await entry.insert(session)

    return RedirectResponse(url=f"/goals/{goal_id}", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/{goal_id}/entries", response_model=list[GoalEntryResponse])
async def list_entries(
    goal_id: uuid.UUID, current_user: CurrentUser, session: SessionDep
):
    """List all entries for a specific goal."""
    goal = await Goal.get(goal_id, session)
    if not goal or goal.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Goal not found")

    result = await session.exec(
        select(GoalEntry)
        .where(GoalEntry.goal_id == goal.id)
        .where(GoalEntry.deleted_at.is_(None))
        .order_by(GoalEntry.completed_at.desc())
    )
    entries = result.all()

    return [
        GoalEntryResponse(
            id=entry.id,
            note=entry.note,
            completed_at=entry.completed_at,
            goal_id=entry.goal_id,
        )
        for entry in entries
    ]


@router.delete("/{goal_id}/entries/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_entry(
    goal_id: uuid.UUID,
    entry_id: uuid.UUID,
    current_user: CurrentUser,
    session: SessionDep,
):
    """Delete a goal entry (soft delete)."""
    goal = await Goal.get(goal_id, session)
    if not goal or goal.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Goal not found")

    entry = await GoalEntry.get(entry_id, session)
    if not entry or entry.goal_id != goal.id:
        raise HTTPException(status_code=404, detail="Entry not found")

    await entry.delete(session, is_soft=True)


# Tag management endpoints
@router.get("/tags", response_model=list[TagResponse])
async def list_tags(current_user: CurrentUser, session: SessionDep):
    """List all tags for the current user."""
    result = await session.exec(
        select(Tag)
        .where(Tag.user_id == current_user.id)
        .where(Tag.deleted_at.is_(None))
    )
    tags = result.all()
    return [TagResponse.model_validate(tag) for tag in tags]


@router.post("/tags", status_code=status.HTTP_201_CREATED)
async def create_tag(
    current_user: CurrentUser,
    session: SessionDep,
    name: Annotated[str, Form()],
    color: Annotated[str | None, Form()] = None,
):
    """Create a new tag."""
    tag = Tag(name=name, color=color, user_id=current_user.id)
    await tag.insert(session)
    return RedirectResponse("/goals/new", status_code=status.HTTP_303_SEE_OTHER)


@router.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    tag_id: uuid.UUID, current_user: CurrentUser, session: SessionDep
):
    """Delete a tag (soft delete)."""
    tag = await Tag.get(tag_id, session)
    if not tag or tag.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Tag not found")

    await tag.delete(session, is_soft=True)
