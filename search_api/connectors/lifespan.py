from typing import TYPE_CHECKING

from ollama import AsyncClient as OllamaClient
from qdrant_client import AsyncQdrantClient
from search_api.db.core.config import DBSettings
from search_api.db.core.utils import close_db, init_db


if TYPE_CHECKING:
    from search_api.connectors.app import SearchAPI


class SearchApiLifespan:
    def __init__(
        self,
        db_settings: DBSettings,
        ollama_client: OllamaClient,
        qdrant_client: AsyncQdrantClient
    ) -> None:
        self._db_settings = db_settings
        self._ollama_client = ollama_client
        self._qdrant_client = qdrant_client

    def __call__(self, api: "SearchAPI"):
        return self

    async def __aenter__(self):
        init_db(self._db_settings)

    async def __aexit__(self, exc_type, exc, tb):
        await close_db()
        await self._ollama_client.close()
        await self._qdrant_client.close()
