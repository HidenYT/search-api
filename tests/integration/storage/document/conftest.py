import pytest
import pytest_asyncio
from qdrant_client import AsyncQdrantClient
from search_api.db.vector.qdrant.config import QdrantSettings
from search_api.llm.abstract import IEmbedder
from search_api.storage.document.storage import DocumentStorage


class MockEmbedder(IEmbedder):
    def __init__(self, embedding: list[float] | None = None) -> None:
        self._embedding = embedding or [0.1, 0.2, 0.3]

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._embedding for _ in texts]


@pytest.fixture
def mock_embedder() -> IEmbedder:
    return MockEmbedder()


@pytest.fixture
def document_storage(
    qdrant_client: AsyncQdrantClient,
    qdrant_settings: QdrantSettings,
    mock_embedder: IEmbedder,
) -> DocumentStorage:
    return DocumentStorage(
        qdrant_client=qdrant_client,
        qdrant_settings=qdrant_settings,
        embedder=mock_embedder,
    )
