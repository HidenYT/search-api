
import logging
from uuid import uuid4

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import PointStruct
from sqlalchemy import select

from search_api.db.core.entities import Client as DBClient
from search_api.db.core.utils import get_session
from search_api.db.vector.qdrant.config import QdrantSettings
from search_api.db.vector.qdrant.model import DocumentPayload
from search_api.entity import Document
from search_api.llm.abstract import IEmbedder
from search_api.storage.document.abstract import IDocumentStorage
from search_api.storage.document.model import CreateDocumentRequest
from search_api.storage.errors import EntityCreationError, EntityIntegrityError

logger = logging.getLogger(__name__)

class DocumentStorage(IDocumentStorage):
    def __init__(self, qdrant_client: AsyncQdrantClient, qdrant_settings: QdrantSettings, embedder: IEmbedder) -> None:
        self._qdrant_client = qdrant_client
        self._embedder = embedder
        self._qdrant_settings = qdrant_settings

    async def create_document(self, request: CreateDocumentRequest) -> Document:
        async with get_session() as session:
            result = await session.execute(
                select(DBClient).where(DBClient.id == request.client_id)
            )
            if result.scalar() is None:
                raise EntityIntegrityError("No client found with such client_id")

        try:
            embedding = (await self._embedder.embed([request.content]))[0]
        except Exception:
            raise EntityCreationError("Embedding error")

        point_id = self._make_point_id()
        payload = DocumentPayload(client_id=request.client_id, title=request.title, content=request.content)
        payload_dict = payload.model_dump()
        try:
            await self._qdrant_client.upsert(
                collection_name=self._qdrant_settings.collection,
                points=[
                    PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload=payload_dict,
                    )
                ]
            )
        except Exception:
            raise EntityCreationError("Vector db error")

        logger.info("Created document with id %s", point_id)
        return Document(id=point_id, **payload_dict)

    def _make_point_id(self) -> str:
        return str(uuid4())

    async def get_documents_by_ids(self, ids: list[str]) -> list[Document]:
        points = await self._qdrant_client.retrieve(
            collection_name=self._qdrant_settings.collection,
            ids=ids,
        )
        return [
            Document(id=str(point.id), **point.payload)  # type: ignore[arg-type]
            for point in points
        ]
