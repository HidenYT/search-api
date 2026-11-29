from fastapi import APIRouter, FastAPI
from search_api.api.clients.clients_handler import ClientsHandler
from search_api.api.clients.documents_handler import ClientDocumentsHandler
from search_api.api.search.search_handler import SearchHandler
from search_api.connectors.lifespan import SearchApiLifespan
from search_api.connectors.logging_middleware import RequestLoggingMiddleware


class SearchAPI(FastAPI):
    def __init__(
        self,
        lifespan: SearchApiLifespan,
        user_handler: ClientsHandler,
        documents_handler: ClientDocumentsHandler,
        search_handler: SearchHandler,
    ) -> None:
        super().__init__(lifespan=lifespan)
        self.add_middleware(RequestLoggingMiddleware)

        self._user_handler = user_handler
        self._documents_handler = documents_handler
        self._search_handler = search_handler

        self.include_router(self._get_clients_router())
        self.include_router(self._get_search_router())

    def _get_clients_router(self) -> APIRouter:
        router = APIRouter(prefix="/clients")
        router.add_api_route("", self._user_handler.create_client, methods=["POST"])
        router.add_api_route("/{id}/documents", self._documents_handler.add_document, methods=["POST"])
        return router

    def _get_search_router(self) -> APIRouter:
        router = APIRouter(prefix="/search")
        router.add_api_route("", self._search_handler.search, methods=["POST"])
        return router
