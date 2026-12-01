import pytest
from search_api.db.core.entities import Client as DBClient
from search_api.storage.client.model import CreateClientRequest
from search_api.storage.client.storage import ClientStorage
from sqlalchemy import select
from sqlalchemy.orm import selectinload


@pytest.fixture
def storage():
    return ClientStorage()


@pytest.mark.asyncio
class TestClientStorage:
    async def test_create_client_persists_in_database(self, storage, db_session) -> None:
        request = CreateClientRequest(
            first_name="Ivan",
            last_name="Petrov",
            email="ivan.petrov@example.com",
            description="Developer",
            social_links=["tg://ivan"],
        )

        created = await storage.create_client(request)

        assert created is not None
        assert created.first_name == "Ivan"
        assert created.last_name == "Petrov"
        assert created.email == "ivan.petrov@example.com"
        assert created.description == "Developer"
        assert created.social_links == ["tg://ivan"]

        result = await db_session.execute(
            select(DBClient)
            .options(selectinload(DBClient.social_links))
            .where(DBClient.id == created.id)
        )
        db_client = result.scalar_one_or_none()

        assert db_client is not None
        assert db_client.id == created.id
        assert db_client.first_name == "Ivan"
        assert db_client.last_name == "Petrov"
        assert db_client.email == "ivan.petrov@example.com"
        assert db_client.description == "Developer"
        assert [link.value for link in db_client.social_links] == ["tg://ivan"]
