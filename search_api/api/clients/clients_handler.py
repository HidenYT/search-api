from http.client import BAD_REQUEST

from fastapi import Response
from fastapi.responses import JSONResponse

from search_api.api.clients.model import ClientRequest, ClientResponse
from search_api.storage.client.abstract import IClientStorage
from search_api.storage.client.model import CreateClientRequest
from search_api.storage.errors import CreateEntityError


class ClientsHandler:
    def __init__(self, client_storage: IClientStorage) -> None:
        self._client_creator = client_storage

    async def create_client(self, client: ClientRequest) -> Response:
        create_request = CreateClientRequest(**client.model_dump())
        try:
            ent = await self._client_creator.create_client(create_request)
        except CreateEntityError as e:
            return JSONResponse(status_code=BAD_REQUEST, content={"error": e.__class__.__name__})
        client_out = ClientResponse(**ent.__dict__).model_dump()
        return JSONResponse(status_code=201, content=client_out)
