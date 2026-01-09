"""Content negotiation utilities for HTML/JSON responses."""

from functools import wraps
from typing import Any, Callable

from fastapi import Request
from fastapi.responses import HTMLResponse
from htmlkit import Node


def render_template(template_func: Callable[[Any, Any], Node]):
    """
    Decorator that enables content negotiation between JSON and HTML.

    Templates receive Pydantic models (e.g., GoalResponse, list[GoalResponse])
    NOT plain dicts. This ensures type safety and consistency with API.

    Usage:
        @router.get("/goals")
        @render_template(lambda goals, user: goals_list_template(goals, user))
        async def list_goals(request: Request, current_user: CurrentUser, ...) -> list[GoalResponse]:
            return goals

    For templates needing multiple data sources, return a dict and destructure in template:
        @router.get("/goals/{id}")
        @render_template(lambda data, user: goal_detail_template(data, user))
        async def get_goal(...) -> dict:
            return {"goal": goal_response, "entries": entry_responses}

    - If Accept header contains "text/html": renders using template_func
    - Otherwise: returns JSON response (default FastAPI behavior)
    """

    def decorator(endpoint: Callable):
        @wraps(endpoint)
        async def wrapper(*args, **kwargs):
            # Extract request and current_user from kwargs
            request: Request | None = kwargs.get("request")
            current_user = kwargs.get("current_user")

            # Call the endpoint function
            result = await endpoint(*args, **kwargs)

            # Check Accept header for HTML preference
            if request:
                accept = request.headers.get("accept", "")
                if "text/html" in accept.lower():
                    # Render HTML using template function
                    # Pass result (Pydantic models) and current_user to template
                    html = template_func(result, current_user)
                    return HTMLResponse(content=html.render())

            # Default: return JSON (FastAPI handles serialization)
            return result

        return wrapper

    return decorator
