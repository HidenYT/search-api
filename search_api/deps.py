from search_api.api.clients.clients_handler import ClientsHandler
from search_api.api.clients.documents_handler import ClientDocumentsHandler
from search_api.connectors.app import SearchAPI
from search_api.connectors.lifespan import SearchApiLifespan
from search_api.db.core.config import DBSettings


def create_app() -> SearchAPI:
    db_settings = DBSettings()
    lifespan = SearchApiLifespan(db_settings)
    user_handler = ClientsHandler()
    documents_handler = ClientDocumentsHandler()
    return SearchAPI(
        lifespan=lifespan,
        user_handler=user_handler,
        documents_handler=documents_handler,
    )
