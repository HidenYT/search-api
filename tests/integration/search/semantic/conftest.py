from typing import Any

import pytest
import pytest_asyncio
from qdrant_client import AsyncQdrantClient
from search_api.db.vector.qdrant.config import QdrantSettings
from search_api.llm.abstract import IEmbedder
from search_api.search.semantic.searcher import SemanticSearcher
from search_api.search.semantic.settings import SemanticSearcherSettings
from search_api.storage.document.model import CreateDocumentRequest
from search_api.storage.document.storage import DocumentStorage


class DictEmbedder(IEmbedder):
    def __init__(self, storage: dict[str, list[float]]) -> None:
        self._storage = storage

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._storage.get(text, [0.0] * 3) for text in texts]


@pytest.fixture
def embedder_storage() -> dict[str, list[float]]:
    return {}


@pytest.fixture
def fake_embedder(embedder_storage: dict[str, list[float]]) -> IEmbedder:
    return DictEmbedder(embedder_storage)


@pytest.fixture
def semantic_settings() -> SemanticSearcherSettings:
    return SemanticSearcherSettings(threshold=0.8)


@pytest.fixture
def document_storage(
    qdrant_client: AsyncQdrantClient,
    qdrant_settings: QdrantSettings,
    fake_embedder: IEmbedder,
) -> DocumentStorage:
    return DocumentStorage(
        qdrant_client=qdrant_client,
        qdrant_settings=qdrant_settings,
        embedder=fake_embedder,
    )


@pytest.fixture
def searcher(
    semantic_settings: SemanticSearcherSettings,
    fake_embedder: IEmbedder,
    qdrant_client: AsyncQdrantClient,
    qdrant_settings: QdrantSettings,
    document_storage: DocumentStorage,
) -> SemanticSearcher:
    return SemanticSearcher(
        settings=semantic_settings,
        embedder=fake_embedder,
        qdrant_client=qdrant_client,
        qdrant_settings=qdrant_settings,
        document_storage=document_storage,
    )


@pytest_asyncio.fixture
async def test_client(insert_client) -> str:
    return await insert_client(
        client_id="test-client",
        first_name="Test",
        last_name="Client",
        email="test-client@example.com",
    )


@pytest_asyncio.fixture
async def insert_document(
    document_storage: DocumentStorage,
    embedder_storage: dict[str, list[float]],
    ensure_qdrant_collection,
) -> Any:
    async def _insert(
        text: str,
        vector: list[float],
        client_id: str = "test-client",
        title: str | None = None,
    ) -> str:
        embedder_storage[text] = vector
        result = await document_storage.create_document(
            CreateDocumentRequest(
                client_id=client_id,
                title=title or f"title for {text}",
                content=text,
            )
        )
        return result.id

    return _insert
