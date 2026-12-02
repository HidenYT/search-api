import logging

from qdrant_client import AsyncQdrantClient

from search_api.db.vector.qdrant.config import QdrantSettings
from search_api.entity import Document, SearchEntityType
from search_api.llm.abstract import IEmbedder
from search_api.search.abstract import ISearcher
from search_api.search.model import SearchRequest, SearchResult
from search_api.search.semantic.settings import SemanticSearcherSettings
from search_api.storage.document.abstract import IDocumentStorage


logger = logging.getLogger(__name__)

class SemanticSearcher(ISearcher):
    def __init__(
        self,
        settings: SemanticSearcherSettings,
        embedder: IEmbedder,
        qdrant_client: AsyncQdrantClient,
        qdrant_settings: QdrantSettings,
        document_storage: IDocumentStorage,
    ) -> None:
        self._settings = settings
        self._embedder = embedder
        self._qdrant_client = qdrant_client
        self._qdrant_settings = qdrant_settings
        self._document_storage = document_storage

    async def search(self, request: SearchRequest) -> list[SearchResult]:
        embeddings = await self._embedder.embed([request.text])
        if not embeddings:
            logger.warning("No embeddings")
            return []

        embedding = embeddings[0]

        search_response = await self._qdrant_client.query_points(
            collection_name=self._qdrant_settings.collection,
            query=embedding,  # type: ignore[arg-type]
        )

        filtered_points = [
            point for point in search_response.points
            if point.score >= self._settings.threshold
        ]

        if not filtered_points:
            return []

        documents = [Document(id=point.id, **point.payload) for point in filtered_points]  # type: ignore[arg-type]

        return [
            SearchResult(entity_type=SearchEntityType.DOCUMENT, entity=doc)
            for doc in documents
        ]
