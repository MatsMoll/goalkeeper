from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from sqlmodel import SQLModel

from goalkeeper.pages.welcome import welcome_page
from goalkeeper.db.model import engine
from goalkeeper.routes import auth, goals

# Import all models so SQLModel can create tables
from goalkeeper.db.models import User, AuthToken, Goal, GoalEntry, Tag, GoalTag, Milestone  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager - creates database tables on startup."""

    async with engine().begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan, title="Goalkeeper", version="0.1.0")

# Register routers
app.include_router(auth.router)
app.include_router(goals.router)


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the welcome/landing page."""
    return HTMLResponse(content=welcome_page().render())
