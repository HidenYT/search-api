from typing import cast

import punq

from search_api.api.clients.documents_handler import ClientDocumentsHandler
from search_api.connectors.app import SearchAPI
from search_api.api.clients.clients_handler import ClientsHandler


def get_container() -> punq.Container:
    container = punq.Container()
    container.register(SearchAPI, SearchAPI)
    container.register(ClientsHandler, ClientsHandler)
    container.register(ClientDocumentsHandler, ClientDocumentsHandler)
    return cast(punq.Container, container)
