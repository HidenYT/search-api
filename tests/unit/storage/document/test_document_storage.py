import pytest
from pytest_mock import MockerFixture
from search_api.storage.document.model import CreateDocumentRequest
from search_api.storage.document.storage import DocumentStorage
from search_api.storage.errors import EntityCreationError


@pytest.fixture
def mocked_session(mocker: MockerFixture) -> None:
    session = mocker.AsyncMock()
    session.__aenter__.return_value = session
    result = mocker.MagicMock()
    result.scalar.return_value = object()
    session.execute.return_value = result

    mocker.patch("search_api.storage.document.storage.get_session", return_value=session)


@pytest.fixture
def document_request() -> CreateDocumentRequest:
    return CreateDocumentRequest(
        client_id="client-1",
        title="Test Doc",
        content="Hello world",
    )


@pytest.fixture
def storage(mocker: MockerFixture) -> DocumentStorage:
    from search_api.db.vector.qdrant.config import QdrantSettings

    return DocumentStorage(
        qdrant_client=mocker.AsyncMock(),
        qdrant_settings=QdrantSettings(),
        embedder=mocker.AsyncMock(),
    )


@pytest.mark.asyncio
@pytest.mark.usefixtures("mocked_session")
class TestDocumentStorage:
    async def test_create_document_raises_entity_creation_error_when_embedder_fails(
        self,
        storage: DocumentStorage,
        document_request: CreateDocumentRequest,
    ) -> None:
        storage._embedder.embed.side_effect = RuntimeError("embed failed")

        with pytest.raises(EntityCreationError):
            await storage.create_document(document_request)

    async def test_create_document_raises_entity_creation_error_when_qdrant_fails(
        self,
        storage: DocumentStorage,
        document_request: CreateDocumentRequest,
    ) -> None:
        storage._qdrant_client.upsert.side_effect = RuntimeError("qdrant failed")

        with pytest.raises(EntityCreationError):
            await storage.create_document(document_request)
