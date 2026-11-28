
import asyncio

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import PointStruct
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from search_api.db.core.entities import Document as DBDocument
from search_api.db.core.utils import get_session
from search_api.db.vector.qdrant.config import QdrantSettings
from search_api.entity import Document
from search_api.llm.abstract import IEmbedder
from search_api.storage.document.abstract import IDocumentStorage
from search_api.storage.document.model import CreateDocumentRequest
from search_api.storage.errors import CreateEntityError


class DocumentStorage(IDocumentStorage):
    def __init__(self, qdrant_client: AsyncQdrantClient, qdrant_settings: QdrantSettings, embedder: IEmbedder) -> None:
        self._qdrant_client = qdrant_client
        self._embedder = embedder
        self._qdrant_settings = qdrant_settings

    async def create_document(self, request: CreateDocumentRequest) -> Document:
        db_document = DBDocument(client_id=request.client_id, title=request.title, content=request.content)
        embed_task = asyncio.create_task(self._embedder.embed([request.content]))
        try:
            async with get_session() as session:
                session.add(db_document)
                await session.commit()
                await session.refresh(db_document)
        except IntegrityError as e:
            raise CreateEntityError from e
        embedding = (await embed_task)[0]
        await self._qdrant_client.upsert(
            collection_name=self._qdrant_settings.collection,
            points=[PointStruct(id=db_document.id, vector=embedding)]
        )
        return Document(id=db_document.id, created_at=db_document.created_at, **request.__dict__)

    async def get_documents_by_ids(self, ids: list[str]) -> list[Document]:
        async with get_session() as session:
            result = await session.execute(
                select(DBDocument).where(DBDocument.id.in_(ids))
            )
        db_documents = result.scalars().all()
        return [
            Document(
                id=db_document.id,
                client_id=db_document.client_id,
                title=db_document.title,
                content=db_document.content,
                created_at=db_document.created_at,
            )
            for db_document in db_documents
        ]
