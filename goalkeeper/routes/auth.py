"""Authentication routes for signup, login, and logout."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, status, Request, Form, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel, EmailStr
from sqlmodel import select

from goalkeeper.auth.dependencies import CurrentUser
from goalkeeper.auth.security import get_password_hash, verify_password
from goalkeeper.db.model import SessionDep
from goalkeeper.db.models.auth_token import AuthToken
from goalkeeper.db.models.user import User
from goalkeeper.pages.auth_pages import login_page, signup_page

router = APIRouter(prefix="/auth", tags=["authentication"])


# Schemas
class SignupRequest(BaseModel):
    """Request model for user signup."""

    email: EmailStr
    username: str
    password: str


class LoginRequest(BaseModel):
    """Request model for user login."""

    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Response model for successful authentication."""

    token: str
    user_id: str
    username: str


# Endpoints
@router.get("/signup", response_class=HTMLResponse)
async def get_signup_form():
    """Render the signup form."""
    return HTMLResponse(content=signup_page().render())


@router.post("/signup")
async def signup(
    request: Request,
    session: SessionDep,
    username: Annotated[str, Form()],
    email: Annotated[str, Form()],
    password: Annotated[str, Form()],
):
    """Create a new user account. Supports both form data and JSON."""
    # Check if user exists
    result = await session.exec(
        select(User).where((User.email == email) | (User.username == username))
    )
    if result.first():
        # For browser requests, could render error page
        # For now, just raise exception
        raise HTTPException(
            status_code=400, detail="Email or username already registered"
        )

    # Create user
    user = User(
        email=email,
        username=username,
        hashed_password=get_password_hash(password),
    )
    await user.insert(session)

    # Create auth token
    token = AuthToken(user_id=user.id)
    await token.insert(session)

    # Check if request is from browser (form submission)
    content_type = request.headers.get("content-type", "")
    if "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
        # Redirect to goals page with token in cookie
        response = RedirectResponse(url="/goals", status_code=status.HTTP_303_SEE_OTHER)
        response.set_cookie(
            key="auth_token",
            value=token.token,
            httponly=True,
            max_age=30 * 24 * 60 * 60,  # 30 days
            samesite="lax"
        )
        return response

    # Return JSON for API requests
    return AuthResponse(
        token=token.token, user_id=str(user.id), username=user.username
    )


@router.get("/login", response_class=HTMLResponse)
async def get_login_form():
    """Render the login form."""
    return HTMLResponse(content=login_page().render())


@router.post("/login")
async def login(
    request: Request,
    session: SessionDep,
    email: Annotated[str, Form()],
    password: Annotated[str, Form()],
):
    """Authenticate a user and create a session token. Supports both form data and JSON."""
    # Find user by email
    result = await session.exec(select(User).where(User.email == email))
    user = result.first()

    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # Create new auth token
    token = AuthToken(user_id=user.id)
    await token.insert(session)

    # Check if request is from browser (form submission)
    content_type = request.headers.get("content-type", "")
    if "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
        # Redirect to goals page with token in cookie
        response = RedirectResponse(url="/goals", status_code=status.HTTP_303_SEE_OTHER)
        response.set_cookie(
            key="auth_token",
            value=token.token,
            httponly=True,
            max_age=30 * 24 * 60 * 60,  # 30 days
            samesite="lax"
        )
        return response

    # Return JSON for API requests
    return AuthResponse(
        token=token.token, user_id=str(user.id), username=user.username
    )


@router.post("/logout")
async def logout(current_user: CurrentUser, session: SessionDep):
    """Logout the current user by invalidating all tokens."""
    # Soft delete all active tokens for this user
    result = await session.exec(
        select(AuthToken)
        .where(AuthToken.user_id == current_user.id)
        .where(AuthToken.deleted_at.is_(None))
    )
    tokens = result.all()
    for token in tokens:
        await token.delete(session, is_soft=True)

    return RedirectResponse("/", status_code=status.HTTP_308_PERMANENT_REDIRECT)
