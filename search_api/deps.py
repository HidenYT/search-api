from ollama import AsyncClient as OllamaClient
from qdrant_client import AsyncQdrantClient

from search_api.api.clients.clients_handler import ClientsHandler
from search_api.api.clients.documents_handler import ClientDocumentsHandler
from search_api.api.search.search_handler import SearchHandler
from search_api.connectors.app import SearchAPI
from search_api.connectors.lifespan import SearchApiLifespan
from search_api.db.core.config import DBSettings
from search_api.db.vector.qdrant.config import QdrantSettings
from search_api.llm.ollama.embedder import OllamaEmbedder
from search_api.llm.ollama.settings import OllamaSettings
from search_api.search.merged.searcher import MergedSearcher
from search_api.search.semantic.searcher import SemanticSearcher
from search_api.search.semantic.settings import SemanticSearcherSettings
from search_api.search.substr.query_builder import MatchSearchQueryBuilder
from search_api.search.substr.searcher import SubstrSearcher
from search_api.storage.client.storage import ClientStorage
from search_api.storage.document.storage import DocumentStorage


def create_app() -> SearchAPI:
    db_settings = DBSettings()
    client_creator = ClientStorage()
    user_handler = ClientsHandler(client_storage=client_creator)

    qdrant_settings = QdrantSettings()
    qdrant_client = AsyncQdrantClient(url=qdrant_settings.url)

    ollama_settings = OllamaSettings()
    ollama_client = OllamaClient(
        host=ollama_settings.url,
        timeout=ollama_settings.timeout
    )
    ollama_embedder = OllamaEmbedder(client=ollama_client, settings=ollama_settings)

    document_creator = DocumentStorage(
        qdrant_client=qdrant_client,
        qdrant_settings=qdrant_settings,
        embedder=ollama_embedder,
    )
    documents_handler = ClientDocumentsHandler(document_storage=document_creator)
    query_builder = MatchSearchQueryBuilder()
    substr_searcher = SubstrSearcher(query_builder=query_builder)

    semantic_settings = SemanticSearcherSettings()
    semantic_searcher = SemanticSearcher(
        settings=semantic_settings,
        embedder=ollama_embedder,
        qdrant_client=qdrant_client,
        qdrant_settings=qdrant_settings,
        document_storage=document_creator,
    )

    merged_searcher = MergedSearcher(semantic_searcher, substr_searcher)
    search_handler = SearchHandler(searcher=merged_searcher)

    lifespan = SearchApiLifespan(
        db_settings=db_settings,
        ollama_client=ollama_client,
        qdrant_client=qdrant_client,
    )
    return SearchAPI(
        lifespan=lifespan,
        user_handler=user_handler,
        documents_handler=documents_handler,
        search_handler=search_handler,
    )
