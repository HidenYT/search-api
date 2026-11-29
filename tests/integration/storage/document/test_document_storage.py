import pytest
from search_api.storage.document.model import CreateDocumentRequest
from search_api.storage.errors import EntityIntegrityError


@pytest.mark.asyncio
@pytest.mark.usefixtures("ensure_qdrant_collection")
class TestDocumentStorage:
    @pytest.mark.usefixtures("db_session")
    async def test_create_document_client_not_found(
        self,
        document_storage,
    ) -> None:
        request = CreateDocumentRequest(
            client_id="non-existent-client",
            title="Test Doc",
            content="Hello world",
        )

        with pytest.raises(EntityIntegrityError):
            await document_storage.create_document(request)

    async def test_create_document_persists_in_qdrant(
        self,
        document_storage,
        insert_client,
        qdrant_client,
        qdrant_settings,
    ) -> None:
        client_id = await insert_client(
            first_name="Ivan",
            last_name="Petrov",
            email="ivan.petrov@example.com",
        )

        request = CreateDocumentRequest(
            client_id=client_id,
            title="Test Doc",
            content="Hello world",
        )

        created = await document_storage.create_document(request)

        assert created is not None
        assert created.title == "Test Doc"
        assert created.content == "Hello world"
        assert created.client_id == client_id

        # Verify the document really exists in Qdrant
        points = await qdrant_client.retrieve(
            collection_name=qdrant_settings.collection,
            ids=[created.id],
        )

        assert len(points) == 1
        assert points[0].payload["title"] == "Test Doc"
        assert points[0].payload["content"] == "Hello world"
        assert points[0].payload["client_id"] == client_id
