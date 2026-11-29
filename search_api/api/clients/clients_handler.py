from http.client import BAD_REQUEST

from fastapi import HTTPException, Response
from fastapi.responses import JSONResponse

from search_api.api.clients.model import ClientRequest, ClientResponse
from search_api.storage.client.abstract import IClientStorage
from search_api.storage.client.model import CreateClientRequest
from search_api.storage.errors import EntityIntegrityError


class ClientsHandler:
    def __init__(self, client_storage: IClientStorage) -> None:
        self._client_creator = client_storage

    async def create_client(self, client: ClientRequest) -> Response:
        create_request = CreateClientRequest(**client.model_dump())
        try:
            ent = await self._client_creator.create_client(create_request)
        except EntityIntegrityError as e:
            raise HTTPException(status_code=BAD_REQUEST, detail=str(e))
        client_out = ClientResponse(**ent.__dict__).model_dump()
        return JSONResponse(status_code=201, content=client_out)
