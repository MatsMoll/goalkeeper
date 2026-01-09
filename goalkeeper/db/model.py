from functools import lru_cache
from typing import Annotated, Any
from typing_extensions import Self
from datetime import datetime, timezone
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import SQLModel, Field, DateTime, select

from sqlmodel.main import SQLModelMetaclass

from pydantic import BaseModel
import uuid

from goalkeeper.settings import AppSettings 

@lru_cache
def engine() -> AsyncEngine:
    settings = AppSettings() # type: ignore
    return create_async_engine(settings.psql_uri.encoded_string())


async def session():
    async with AsyncSession(engine(), expire_on_commit=False) as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(session)]

class Model(SQLModel, metaclass=SQLModelMetaclass):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    created_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc), sa_type=DateTime(timezone=True))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc), sa_type=DateTime(timezone=True))
    deleted_at: datetime | None = Field(default=None, sa_type=DateTime(timezone=True))


    @classmethod
    async def get(cls, id: uuid.UUID, session: AsyncSession) -> Self | None:
        query = await session.exec(
            select(cls).where(cls.id == id, cls.deleted_at.is_(None))
        )
        value = query.first()
        if value is None:
            return value

        return value

    async def delete(self, session: AsyncSession, is_soft: bool = True) -> None:
        if is_soft:
            self.deleted_at = datetime.now(tz=timezone.utc)
            session.add(self)
            await session.commit()
        else:
            await session.delete(self)


    async def insert(self, session: AsyncSession) -> Self:
        session.add(self)
        await session.commit()
        await session.refresh(self)
        return self

    async def update(self, session: AsyncSession, new_values: BaseModel | dict[str, Any] | None = None) -> Self:
        if new_values:
            self.sqlmodel_update(new_values)
        self.updated_at = datetime.now(tz=timezone.utc)
        session.add(self)
        await session.commit()
        await session.refresh(self)
        return self



