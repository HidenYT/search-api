from http.client import BAD_REQUEST

from fastapi import Response
from fastapi.responses import JSONResponse

from search_api.creators.abstract import IEntityCreator
from search_api.api.clients.model import ClientRequest, ClientResponse
from search_api.entity import Client
from search_api.creators.errors import EntityCreationError


class ClientsHandler:
    def __init__(self, client_creator: IEntityCreator[ClientRequest, Client]) -> None:
        self._client_creator = client_creator

    async def create_client(self, client: ClientRequest) -> Response:
        try:
            ent = await self._client_creator.create_entity(client)
        except EntityCreationError as e:
            return JSONResponse(status_code=BAD_REQUEST, content={"error": e.__class__.__name__})
        client_out = ClientResponse(**ent.__dict__).model_dump()
        return JSONResponse(status_code=201, content=client_out)
