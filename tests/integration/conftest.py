import asyncio
import sys
from collections.abc import AsyncGenerator
from uuid import uuid4

import pytest_asyncio
from sqlalchemy import delete, insert, text
from sqlalchemy.ext.asyncio import create_async_engine

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from search_api.db.core.config import DBSettings  # noqa: E402
from search_api.db.core.entities import Base, Client as DBClient  # noqa: E402
from search_api.db.core.session import LocalAsyncSession  # noqa: E402
from search_api.db.core.utils import close_db, get_session, init_db  # noqa: E402

TEST_DB_NAME = "test_db"


async def _create_test_database() -> None:
    settings = DBSettings(db_name="postgres")
    engine = create_async_engine(settings.url)
    async with engine.connect() as conn:
        await conn.execution_options(isolation_level="AUTOCOMMIT")
        result = await conn.execute(
            text(f"SELECT 1 FROM pg_database WHERE datname = '{TEST_DB_NAME}'"),
        )
        if not result.scalar():
            await conn.execute(text(f'CREATE DATABASE {TEST_DB_NAME}'))
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator:
    await _create_test_database()
    settings = DBSettings(db_name=TEST_DB_NAME)
    init_db(settings)

    engine = LocalAsyncSession.kw.get("bind")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with get_session() as session:
        yield session
        await session.execute(delete(DBClient))
        await session.commit()

    await close_db()


@pytest_asyncio.fixture
async def insert_client(db_session):
    async def _insert(
        *,
        first_name: str,
        last_name: str,
        email: str,
        description: str | None = None,
        social_links: list[str] | None = None,
        client_id: str | None = None,
    ) -> str:
        if client_id is None:
            client_id = str(uuid4())
        if social_links is None:
            social_links = []

        await db_session.execute(
            insert(DBClient).values(
                id=client_id,
                first_name=first_name,
                last_name=last_name,
                email=email,
                description=description,
                social_links=social_links,
            )
        )
        await db_session.commit()
        return client_id

    return _insert


@pytest_asyncio.fixture
async def delete_client(db_session):
    async def _delete(client_id: str) -> None:
        await db_session.execute(delete(DBClient).where(DBClient.id == client_id))
        await db_session.commit()

    return _delete
