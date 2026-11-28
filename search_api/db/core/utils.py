from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
)

from search_api.db.core.session import LocalAsyncSession
from search_api.db.core.config import DBSettings
from sqlalchemy.ext.asyncio import AsyncEngine


def init_db(settings: DBSettings) -> None:
    engine = create_async_engine(settings.url, echo=False, pool_pre_ping=True)

    LocalAsyncSession.configure(bind=engine)


async def close_db() -> None:
    engine: AsyncEngine = LocalAsyncSession.kw.get("bind")
    if engine is not None:
        await engine.dispose()


@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with LocalAsyncSession() as session:
        yield session
