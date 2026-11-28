from search_api.api.clients.client_creator import ClientCreator
from search_api.api.clients.clients_handler import ClientsHandler
from search_api.api.clients.document_creator import DocumentCreator
from search_api.api.clients.documents_handler import ClientDocumentsHandler
from search_api.api.search.search_handler import SearchHandler
from search_api.connectors.app import SearchAPI
from search_api.connectors.lifespan import SearchApiLifespan
from search_api.db.core.config import DBSettings
from search_api.search.substr.query_builder import MatchSearchQueryBuilder
from search_api.search.substr.searcher import SubstrSearcher


def create_app() -> SearchAPI:
    db_settings = DBSettings()
    lifespan = SearchApiLifespan(db_settings)
    client_creator = ClientCreator()
    user_handler = ClientsHandler(client_creator=client_creator)
    document_creator = DocumentCreator()
    documents_handler = ClientDocumentsHandler(document_creator=document_creator)
    query_builder = MatchSearchQueryBuilder()
    searcher = SubstrSearcher(query_builder=query_builder)
    search_handler = SearchHandler(searcher=searcher)
    return SearchAPI(
        lifespan=lifespan,
        user_handler=user_handler,
        documents_handler=documents_handler,
        search_handler=search_handler,
    )
