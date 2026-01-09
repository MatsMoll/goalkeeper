"""Goal tracking page templates for listing and viewing goals."""

from datetime import date, datetime, timedelta

from htmlkit import Node, div, h1, h2, h3, p, a, button, span, form, label, input, textarea, select, option, datalist
from htmlkit.tags import unwrap

from goalkeeper.db.models import User, Tag
from goalkeeper.db.models.goal import GoalDuration, ChunkType
from goalkeeper.schemas.goals import GoalResponse, GoalEntryResponse, MilestoneResponse
from goalkeeper.pages.layout import base_layout


def _duration_priority(goal: GoalResponse) -> int:
    """Get priority for duration sorting (lower number = higher priority).

    Args:
        goal: Goal response object

    Returns:
        Priority value (0 for long-term, 1 for medium-term, 2 for short-term)
    """
    duration_order = {
        GoalDuration.LONG_TERM.value: 0,
        GoalDuration.MEDIUM_TERM.value: 1,
        GoalDuration.SHORT_TERM.value: 2,
    }
    return duration_order.get(goal.duration.value if isinstance(goal.duration, GoalDuration) else goal.duration, 1)


def _group_and_sort_goals(goals: list[GoalResponse]) -> list[tuple[str, list[GoalResponse]]]:
    """Group goals by tags and sort by duration within each group.

    Goals with multiple tags appear in each tag group.
    Goals with no tags appear in an "Untagged" group.
    Within each group, goals are sorted by duration (long > medium > short).

    Args:
        goals: List of goal response objects

    Returns:
        List of tuples (tag_name, list_of_goals_for_that_tag)
    """
    from collections import defaultdict

    tag_groups = defaultdict(list)

    for goal in goals:
        if not goal.tags:
            # Add to untagged group
            tag_groups["Untagged"].append(goal)
        else:
            # Add to each tag group
            for tag in goal.tags:
                tag_groups[tag.name].append(goal)

    # Sort goals within each group by duration
    for tag_name in tag_groups:
        tag_groups[tag_name].sort(key=_duration_priority)

    # Sort tag groups: "Untagged" last, others alphabetically
    sorted_groups = sorted(
        tag_groups.items(),
        key=lambda x: (x[0] == "Untagged", x[0])
    )

    return sorted_groups


def goals_list_template(goals: list[GoalResponse], user: User) -> Node:
    """Generate goals list page with grid of goal cards grouped by tags.

    Args:
        goals: List of goal response objects with progress data
        user: Authenticated user

    Returns:
        Node: Complete HTML page with goals grid grouped by tags and sorted by duration
    """
    if not goals:
        return base_layout(
            "My Goals - Goalkeeper",
            div(
                div(
                    h1("My Goals", class_="text-4xl font-bold text-gray-900"),
                    a(
                        "+ New Goal",
                        href="/goals/new",
                        class_="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-semibold px-6 py-3 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg"
                    ),
                    class_="flex justify-between items-center mb-8"
                ),
                div(
                    div(
                        span("🥅", class_="text-6xl mb-4 block"),
                        h2("No goals yet", class_="text-2xl font-bold text-gray-700 mb-2"),
                        p(
                            "Start tracking your first goal and watch your progress grow!",
                            class_="text-gray-600 mb-6"
                        ),
                        a(
                            "Create Your First Goal",
                            href="/goals/new",
                            class_="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-semibold px-6 py-3 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg inline-block"
                        ),
                        class_="text-center"
                    ),
                    class_="bg-white rounded-xl shadow-md p-12 max-w-md mx-auto mt-12"
                ),
                class_="max-w-7xl mx-auto"
            ),
            user=user
        )

    # Group goals by tags and sort by duration within each group
    grouped_goals = _group_and_sort_goals(goals)

    return base_layout(
        "My Goals - Goalkeeper",
        div(
            # Page header
            div(
                h1("My Goals", class_="text-4xl font-bold text-gray-900"),
                a(
                    "+ New Goal",
                    href="/goals/new",
                    class_="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-semibold px-6 py-3 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg"
                ),
                class_="flex justify-between items-center mb-8"
            ),

            # Goals grouped by tags
            *[
                div(
                    # Tag header
                    h2(
                        tag_name,
                        class_="text-2xl font-bold text-gray-800 mb-4 pb-2 border-b-2 border-blue-500"
                    ),
                    # Goals grid for this tag
                    div(
                        *[_goal_card(goal) for goal in tag_goals],
                        class_="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
                    ),
                    class_="mb-10"
                )
                for tag_name, tag_goals in grouped_goals
            ],

            class_="max-w-7xl mx-auto"
        ),
        user=user
    )


def goal_detail_template(data: dict, user: User) -> Node:
    """Generate goal detail page with entry history.

    Args:
        data: Dictionary with 'goal' (GoalResponse) and 'entries' (list[GoalEntryResponse])
        user: Authenticated user

    Returns:
        Node: Complete HTML page with goal details and entries
    """
    goal: GoalResponse = data["goal"]
    entries: list[GoalEntryResponse] = data["entries"]

    return base_layout(
        f"{goal.title} - Goalkeeper",
        # Back link
        div(
            a(
                "← Back to Goals",
                href="/goals",
                class_="text-blue-600 hover:text-blue-700 font-medium mb-6 inline-block"
            ),

            # Goal header card
            div(
                # Title and description
                div(
                    h1(goal.title, class_="text-3xl font-bold text-gray-900 mb-2"),
                    unwrap(
                        goal.description,
                        lambda desc: p(desc, class_="text-gray-600 text-lg")
                    ),
                    class_="mb-6"
                ),

                # Stats grid
                div(
                    _stat_card(
                        label="Progress",
                        value=f"{goal.current_count} / {goal.target_count}",
                        icon="📊"
                    ),
                    _stat_card(
                        label="Completion",
                        value=f"{goal.progress_percentage:.0f}%",
                        icon="✓"
                    ),
                    _stat_card(
                        label="Start Date",
                        value=_format_date(goal.start_date),
                        icon="📅"
                    ),
                    _stat_card(
                        label="End Date",
                        value=_format_date(goal.end_date),
                        icon="🎯"
                    ),
                    class_="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6"
                ),

                # Frequency constraint status (if set)
                unwrap(
                    goal.max_days_between,
                    lambda max_days: div(
                        div(
                            span(
                                "✓ " if goal.frequency_met else "⚠ ",
                                class_=f"text-xl mr-2 {'text-green-600' if goal.frequency_met else 'text-red-600'}"
                            ),
                            span(
                                f"Frequency: Max {max_days} days between sessions",
                                class_="font-semibold text-gray-900"
                            ),
                            class_="flex items-center mb-1"
                        ),
                        unwrap(
                            goal.max_gap_days,
                            lambda gap: p(
                                f"Current max gap: {gap} days" + (" - On track!" if goal.frequency_met else " - Frequency not met"),
                                class_=f"text-sm {'text-green-600' if goal.frequency_met else 'text-red-600'} ml-7"
                            )
                        ),
                        class_=f"p-4 rounded-lg mb-6 {'bg-green-50 border border-green-200' if goal.frequency_met else 'bg-red-50 border border-red-200'}"
                    )
                ),

                # Progress bar
                div(
                    div(
                        div(
                            class_="h-full bg-gradient-to-r from-blue-600 to-indigo-600 rounded-full transition-all duration-500",
                            style=f"width: {min(goal.progress_percentage, 100)}%"
                        ),
                        class_="w-full bg-gray-200 rounded-full h-4 overflow-hidden"
                    ),
                    class_="mb-6"
                ),

                # Add entry button
                form(
                    div(
                        button(
                            "+ Log Progress",
                            type="submit",
                            class_="bg-gradient-to-r from-green-600 to-green-700 hover:from-green-700 hover:to-green-800 text-white font-semibold px-6 py-3 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg"
                        ),
                        class_="text-center"
                    ),
                    method="POST",
                    action=f"/goals/{goal.id}/entries"
                ),

                class_="bg-white rounded-xl shadow-lg p-8 mb-8"
            ),

            # Milestones section (if any)
            unwrap(
                goal.milestones,
                lambda milestones: div(
                    h2("Milestones", class_="text-2xl font-bold text-gray-900 mb-6"),
                    div(
                        *[_milestone_item(milestone) for milestone in milestones],
                        class_="grid grid-cols-1 md:grid-cols-2 gap-4"
                    ),
                    class_="bg-white rounded-xl shadow-lg p-8 mb-8"
                )
            ),

            # Entries section
            div(
                h2("Activity History", class_="text-2xl font-bold text-gray-900 mb-6"),

                # Entries list or empty state
                (
                    div(
                        *[_entry_item(entry) for entry in entries],
                        class_="space-y-4"
                    )
                    if entries
                    else div(
                        p(
                            "No entries yet. Start logging your progress!",
                            class_="text-gray-500 text-center py-8"
                        ),
                        class_="bg-white rounded-lg shadow-md p-6"
                    )
                ),

                class_="bg-white rounded-xl shadow-lg p-8"
            ),

            class_="max-w-4xl mx-auto"
        ),
        user=user
    )


def _goal_card(goal: GoalResponse) -> Node:
    """Create a goal card component for the grid.

    Args:
        goal: Goal response object with progress data

    Returns:
        Node: Styled goal card
    """
    # Determine color based on progress
    if goal.progress_percentage >= 100:
        status_color = "from-green-500 to-green-600"
        status_text = "Completed!"
        status_icon = "🎉"
    elif goal.progress_percentage >= 75:
        status_color = "from-blue-500 to-blue-600"
        status_text = "Almost there!"
        status_icon = "💪"
    elif goal.progress_percentage >= 50:
        status_color = "from-indigo-500 to-indigo-600"
        status_text = "Making progress"
        status_icon = "📈"
    else:
        status_color = "from-purple-500 to-purple-600"
        status_text = "Getting started"
        status_icon = "🚀"

    return a(
        # Status badge
        div(
            span(status_icon, class_="text-2xl mr-2"),
            span(status_text, class_="text-white font-semibold"),
            class_=f"bg-gradient-to-r {status_color} text-white px-4 py-2 rounded-t-lg text-center flex items-center justify-center"
        ),

        # Card content
        div(
            # Title
            h3(goal.title, class_="text-xl font-bold text-gray-900 mb-2"),

            # Description (truncated)
            unwrap(
                goal.description,
                lambda desc: p(desc, class_="text-gray-600 mb-4 text-sm line-clamp-2")
            ),

            # Progress stats
            div(
                span(
                    f"{goal.current_count} / {goal.target_count}",
                    class_="text-2xl font-bold text-gray-900"
                ),
                span("completed", class_="text-gray-600 text-sm ml-2"),
                class_="flex items-baseline mb-3"
            ),

            # Progress bar
            div(
                div(
                    class_=f"h-full bg-gradient-to-r {status_color} rounded-full transition-all duration-500",
                    style=f"width: {min(goal.progress_percentage, 100)}%"
                ),
                class_="w-full bg-gray-200 rounded-full h-2 overflow-hidden mb-4"
            ),

            # Date range
            div(
                span("📅", class_="mr-2"),
                span(
                    f"{_format_date(goal.start_date)} - {_format_date(goal.end_date)}",
                    class_="text-gray-500 text-sm"
                ),
                class_="flex items-center"
            ),

            class_="p-6"
        ),

        href=f"/goals/{goal.id}",
        class_="block bg-white rounded-lg shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden transform hover:-translate-y-1"
    )


def _stat_card(label: str, value: str, icon: str) -> Node:
    """Create a stat card component.

    Args:
        label: Stat label
        value: Stat value
        icon: Emoji icon

    Returns:
        Node: Styled stat card
    """
    return div(
        div(
            span(icon, class_="text-2xl mb-2 block"),
            p(label, class_="text-gray-600 text-sm mb-1"),
            p(value, class_="text-gray-900 font-bold text-lg"),
            class_="text-center"
        ),
        class_="bg-gray-50 rounded-lg p-4 border border-gray-200"
    )


def _entry_item(entry: GoalEntryResponse) -> Node:
    """Create an entry list item component.

    Args:
        entry: Goal entry response object

    Returns:
        Node: Styled entry item
    """
    return div(
        div(
            # Date/time badge
            div(
                span("✓", class_="text-green-600 text-xl mr-2"),
                span(
                    _format_datetime(entry.completed_at),
                    class_="font-semibold text-gray-900"
                ),
                class_="flex items-center mb-2"
            ),

            unwrap(entry.note, lambda note: p(note, class_="text-gray-700 ml-7")),

            class_="flex-1"
        ),

        class_="bg-white border border-gray-200 rounded-lg p-4 hover:border-blue-300 hover:shadow-md transition-all duration-200"
    )


def _milestone_item(milestone: MilestoneResponse) -> Node:
    """Create a milestone list item component.

    Args:
        milestone: Milestone response object

    Returns:
        Node: Styled milestone item
    """
    # Determine status color and icon
    if milestone.is_completed:
        status_color = "bg-green-50 border-green-300"
        icon_color = "text-green-600"
        icon = "✓"
        status_text = "Completed"
    elif milestone.is_overdue:
        status_color = "bg-red-50 border-red-300"
        icon_color = "text-red-600"
        icon = "⚠"
        status_text = "Overdue"
    elif milestone.is_active:
        status_color = "bg-blue-50 border-blue-400"
        icon_color = "text-blue-700"
        icon = "⭐"
        status_text = "Active Now"
    else:
        status_color = "bg-gray-50 border-gray-300"
        icon_color = "text-gray-600"
        icon = "○"
        status_text = "Upcoming"

    return div(
        # Title and status
        div(
            div(
                span(icon, class_=f"{icon_color} text-xl mr-2"),
                h3(milestone.title, class_="font-bold text-gray-900 inline"),
                class_="flex items-center mb-2"
            ),
            span(status_text, class_=f"text-xs font-semibold {icon_color} px-2 py-1 rounded"),
            class_="flex justify-between items-start mb-2"
        ),

        # Description
        unwrap(
            milestone.description,
            lambda desc: p(desc, class_="text-sm text-gray-600 mb-3")
        ),

        # Progress info
        div(
            div(
                span(
                    f"{milestone.current_count} / {milestone.target_count}",
                    class_="text-sm font-semibold text-gray-900"
                ),
                span(
                    f"({milestone.progress_percentage:.0f}%)",
                    class_="text-sm text-gray-600 ml-2"
                ),
                class_="mb-2"
            ),
            # Progress bar
            div(
                div(
                    class_=f"h-2 {icon_color.replace('text-', 'bg-')} rounded-full transition-all duration-500",
                    style=f"width: {min(milestone.progress_percentage, 100)}%"
                ),
                class_="w-full bg-gray-200 rounded-full h-2 overflow-hidden mb-2"
            ),
            div(
                span("📅", class_="mr-1"),
                span(
                    f"Due: {_format_date(milestone.deadline)}",
                    class_="text-xs text-gray-600"
                ),
                class_="text-center"
            ),
        ),

        class_=f"{status_color} border rounded-lg p-4 hover:shadow-md transition-all duration-200"
    )


def _format_date(dt: datetime) -> str:
    """Format datetime as short date string.

    Args:
        dt: Datetime object

    Returns:
        Formatted date string (e.g., "Jan 3, 2026")
    """
    return dt.strftime("%b %d, %Y")


def _format_datetime(dt: datetime) -> str:
    """Format datetime as full date and time string.

    Args:
        dt: Datetime object

    Returns:
        Formatted datetime string (e.g., "Jan 3, 2026 at 2:30 PM")
    """
    return dt.strftime("%b %d, %Y at %I:%M %p")


def goal_create_template(user: User, tags: list[Tag] = []) -> Node:
    """Generate goal creation form page.

    Args:
        user: Authenticated user
        tags: List of user's tags for selection

    Returns:
        Node: Complete HTML page with goal creation form
    """

    start_date = date.today()
    end_date = (start_date + timedelta(days=365)).replace(month=1, day=1)

    return base_layout(
        "Create New Goal - Goalkeeper",
        div(
            # Back link
            a(
                "← Back to Goals",
                href="/goals",
                class_="text-blue-600 hover:text-blue-700 font-medium mb-6 inline-block"
            ),

            # Form card
            div(
                h1("Create New Goal", class_="text-3xl font-bold text-gray-900 mb-6"),

                form(
                    # Title field
                    div(
                        label(
                            "Goal Title",
                            for_="title",
                            class_="block text-sm font-semibold text-gray-700 mb-2"
                        ),
                        input(
                            type="text",
                            name="title",
                            id="title",
                            required=True,
                            placeholder="e.g., Read 10 books",
                            class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        ),
                        class_="mb-6"
                    ),

                    # Description field
                    div(
                        label(
                            "Description (optional)",
                            for_="description",
                            class_="block text-sm font-semibold text-gray-700 mb-2"
                        ),
                        textarea(
                            name="description",
                            id="description",
                            rows="3",
                            placeholder="What's this goal about?",
                            class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        ),
                        class_="mb-6"
                    ),

                    # Date fields row
                    div(
                        # Start date
                        div(
                            label(
                                "Start Date",
                                for_="start_date",
                                class_="block text-sm font-semibold text-gray-700 mb-2"
                            ),
                            input(
                                type="date",
                                name="start_date",
                                id="start_date",
                                required=True,
                                value=start_date.isoformat(),
                                class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                            ),
                            class_="flex-1"
                        ),

                        # End date
                        div(
                            label(
                                "End Date",
                                for_="end_date",
                                class_="block text-sm font-semibold text-gray-700 mb-2"
                            ),
                            input(
                                type="date",
                                name="end_date",
                                id="end_date",
                                required=True,
                                value=end_date.isoformat(),
                                class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                            ),
                            class_="flex-1"
                        ),

                        class_="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6"
                    ),

                    # Target count field
                    div(
                        label(
                            "Target Count",
                            for_="target_count",
                            class_="block text-sm font-semibold text-gray-700 mb-2"
                        ),
                        input(
                            type="number",
                            name="target_count",
                            id="target_count",
                            required=True,
                            min="1",
                            value="1",
                            placeholder="How many times?",
                            class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        ),
                        p(
                            "Set to 1 for one-time goals (e.g., 'Complete marathon'). Use higher numbers for count-based goals (e.g., '10' for 'Read 10 books').",
                            class_="text-sm text-gray-600 mt-2"
                        ),
                        class_="mb-6"
                    ),

                    # Duration field
                    div(
                        label(
                            "Goal Duration",
                            for_="duration",
                            class_="block text-sm font-semibold text-gray-700 mb-2"
                        ),
                        select(
                            option("Short-term / Easy", value=GoalDuration.SHORT_TERM.value),
                            option("Medium-term", value=GoalDuration.MEDIUM_TERM.value, selected=True),
                            option("Long-term / Big Goal", value=GoalDuration.LONG_TERM.value),
                            name="duration",
                            id="duration",
                            class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        ),
                        p(
                            "Choose the complexity/duration level. This helps prioritize your goals.",
                            class_="text-sm text-gray-600 mt-2"
                        ),
                        class_="mb-6"
                    ),

                    # Tags field
                    div(
                        label(
                            "Tags (optional)",
                            for_="tags",
                            class_="block text-sm font-semibold text-gray-700 mb-2"
                        ),
                        input(
                            type="text",
                            name="tags",
                            id="tags",
                            list="tag-suggestions",
                            placeholder="e.g., work, fitness, personal",
                            class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        ),
                        unwrap(
                            tags,
                            lambda tag_list: datalist(
                                *[option(value=tag.name) for tag in tag_list],
                                id="tag-suggestions"
                            )
                        ),
                        p(
                            "Enter tag names separated by commas. Start typing to see suggestions from existing tags, or create new ones.",
                            class_="text-sm text-gray-600 mt-2"
                        ),
                        unwrap(
                            tags,
                            lambda tag_list: div(
                                span("Existing tags: ", class_="font-medium text-gray-700"),
                                *[
                                    span(
                                        tag.name,
                                        class_="inline-block bg-blue-100 text-blue-800 px-2 py-1 rounded text-sm mr-2 mb-2"
                                    )
                                    for tag in tag_list
                                ],
                                class_="mt-2"
                            )
                        ),
                        class_="mb-6"
                    ),

                    # Chunking/Milestone section
                    div(
                        h2("Break Into Smaller Chunks (Optional)", class_="text-xl font-bold text-gray-800 mb-4"),
                        p(
                            "For big goals, break them into manageable milestones to stay on track.",
                            class_="text-gray-600 mb-4"
                        ),

                        # Chunk type
                        div(
                            label(
                                "Chunk Type",
                                for_="chunk_type",
                                class_="block text-sm font-semibold text-gray-700 mb-2"
                            ),
                            select(
                                option("No chunking", value=ChunkType.NONE.value, selected=True),
                                option("Monthly milestones", value=ChunkType.MONTHLY.value),
                                option("Weekly milestones", value=ChunkType.WEEKLY.value),
                                name="chunk_type",
                                id="chunk_type",
                                class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                            ),
                            p(
                                "Choose how to break down your goal into smaller milestones.",
                                class_="text-sm text-gray-600 mt-2"
                            ),
                            class_="mb-4"
                        ),

                        # Chunk size
                        div(
                            label(
                                "Target Per Chunk (optional)",
                                for_="chunk_size",
                                class_="block text-sm font-semibold text-gray-700 mb-2"
                            ),
                            input(
                                type="number",
                                name="chunk_size",
                                id="chunk_size",
                                min="1",
                                placeholder="e.g., 12 per month",
                                class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                            ),
                            p(
                                "Specific target for each chunk. Leave empty for automatic calculation.",
                                class_="text-sm text-gray-600 mt-2"
                            ),
                            class_="mb-4"
                        ),

                        # Max days between
                        div(
                            label(
                                "Max Days Between Sessions (optional)",
                                for_="max_days_between",
                                class_="block text-sm font-semibold text-gray-700 mb-2"
                            ),
                            input(
                                type="number",
                                name="max_days_between",
                                id="max_days_between",
                                min="1",
                                placeholder="e.g., 4 days",
                                class_="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                            ),
                            p(
                                "Set a frequency constraint. You'll be alerted if you exceed this gap.",
                                class_="text-sm text-gray-600 mt-2"
                            ),
                            class_="mb-4"
                        ),

                        class_="mb-8 p-6 bg-gray-50 rounded-lg border border-gray-200"
                    ),

                    # Submit button
                    div(
                        button(
                            "Create Goal",
                            type="submit",
                            class_="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold py-4 px-6 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg text-lg"
                        ),
                        class_="text-center"
                    ),

                    method="POST",
                    action="/goals",
                    class_="space-y-4"
                ),

                class_="bg-white rounded-xl shadow-lg p-8 max-w-2xl mx-auto"
            ),

            class_="max-w-4xl mx-auto"
        ),
        user=user
    )
