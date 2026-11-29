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

    async def test_get_documents_by_ids(
        self,
        document_storage,
        insert_client,
    ) -> None:
        client_id = await insert_client(
            first_name="Ivan",
            last_name="Petrov",
            email="ivan.petrov@example.com",
        )

        created_ids: list[str] = []
        expected_docs = [
            ("Test Doc 1", "Hello world 1"),
            ("Test Doc 2", "Hello world 2"),
            ("Test Doc 3", "Hello world 3"),
        ]

        for title, content in expected_docs:
            request = CreateDocumentRequest(
                client_id=client_id,
                title=title,
                content=content,
            )
            created = await document_storage.create_document(request)
            created_ids.append(created.id)

        documents = await document_storage.get_documents_by_ids(created_ids)

        assert len(documents) == len(expected_docs)
        returned_titles = {doc.title for doc in documents}
        returned_contents = {doc.content for doc in documents}
        assert returned_titles == {title for title, _ in expected_docs}
        assert returned_contents == {content for _, content in expected_docs}
        for doc in documents:
            assert doc.client_id == client_id
