"""Authentication dependencies for FastAPI endpoints."""

from datetime import datetime, timezone
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import select

from goalkeeper.db.model import SessionDep
from goalkeeper.db.models.auth_token import AuthToken
from goalkeeper.db.models.user import User

# auto_error=False allows the dependency to return None instead of raising 401
security = HTTPBearer(auto_error=False)


async def get_current_user(
    session: SessionDep,
    auth_token_cookie: str | None = Cookie(None, alias="auth_token"),
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> User:
    """Get the current authenticated user from cookie or bearer token.

    Checks for authentication in this order:
    1. auth_token cookie (for browser sessions)
    2. Authorization header with bearer token (for API clients)
    """
    # Try to get token from cookie first (browser auth)
    token = auth_token_cookie

    # If no cookie, try bearer token from Authorization header (API auth)
    if not token and credentials:
        token = credentials.credentials

    # If neither cookie nor bearer token present, reject
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide either auth_token cookie or Authorization header.",
        )

    # Find token in database
    result = await session.execute(
        select(AuthToken)
        .where(AuthToken.token == token)
        .where(AuthToken.deleted_at.is_(None))
    )
    auth_token = result.scalar_one_or_none()

    if not auth_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )

    # Check if token is expired
    if auth_token.expires_at < datetime.now(tz=timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired"
        )

    # Get user
    user = await User.get(auth_token.user_id, session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )

    return user


# Type alias for dependency injection
CurrentUser = Annotated[User, Depends(get_current_user)]
