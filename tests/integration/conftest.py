import asyncio
import sys
from collections.abc import AsyncGenerator
from contextlib import contextmanager
from uuid import uuid4

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams
from search_api.db.core.config import DBSettings
from search_api.db.core.entities import Client as DBClient
from search_api.db.core.entities import SoicalLink
from search_api.db.core.utils import close_db, get_session, init_db
from search_api.db.vector.qdrant.config import QdrantSettings
from sqlalchemy import delete, text
from sqlalchemy.ext.asyncio import create_async_engine


if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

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


@contextmanager
def run_migrations(database_url: str):
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", database_url)

    command.upgrade(alembic_cfg, "head")
    yield
    command.downgrade(alembic_cfg, "base")


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator:
    await _create_test_database()
    settings = DBSettings(db_name=TEST_DB_NAME)
    init_db(settings)

    with run_migrations(settings.url.render_as_string(hide_password=False)):
        async with get_session() as session:
            yield session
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

        db_client = DBClient(
            id=client_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            description=description,
        )
        db_session.add(db_client)
        for link in social_links:
            db_session.add(SoicalLink(client=db_client, value=link))
        await db_session.commit()
        return client_id

    return _insert


@pytest_asyncio.fixture
async def delete_client(db_session):
    async def _delete(client_id: str) -> None:
        await db_session.execute(delete(DBClient).where(DBClient.id == client_id))
        await db_session.commit()

    return _delete


@pytest.fixture
def qdrant_settings() -> QdrantSettings:
    settings = QdrantSettings(collection=TEST_DB_NAME, vector_sz=3)
    return settings


@pytest_asyncio.fixture
async def qdrant_client(qdrant_settings: QdrantSettings) -> AsyncGenerator:
    client = AsyncQdrantClient(url=qdrant_settings.url)
    yield client
    await client.close()


@pytest_asyncio.fixture
async def ensure_qdrant_collection(qdrant_client: AsyncQdrantClient, qdrant_settings: QdrantSettings):
    collections = await qdrant_client.get_collections()
    exists = any(c.name == qdrant_settings.collection for c in collections.collections)
    if not exists:
        await qdrant_client.create_collection(
            collection_name=qdrant_settings.collection,
            vectors_config=VectorParams(
                size=qdrant_settings.vector_sz,
                distance=Distance.COSINE,
            ),
        )
    yield
    await qdrant_client.delete_collection(collection_name=qdrant_settings.collection)
