from fastapi import Response

from search_api.api.clients.entity import ClientModel


class ClientsHandler:
    async def create_client(self, user: ClientModel) -> Response:
        return Response(status_code=201)
