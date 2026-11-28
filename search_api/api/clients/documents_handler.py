from http.client import BAD_REQUEST

from fastapi import Response
from fastapi.responses import JSONResponse

from search_api.api.clients.document_creator import DocumentCreatorRequest
from search_api.api.clients.model import DocumentRequest, DocumentResponse
from search_api.creators.abstract import IEntityCreator
from search_api.creators.errors import EntityCreationError
from search_api.entity import Document


class ClientDocumentsHandler:
    def __init__(self, document_creator: IEntityCreator[DocumentCreatorRequest, Document]):
        self._document_creator = document_creator

    async def add_document(self, client_id: str, document: DocumentRequest) -> Response:
        creator_request = DocumentCreatorRequest(client_id=client_id, title=document.title)
        try:
            ent = await self._document_creator.create_entity(creator_request)
        except EntityCreationError as e:
            return JSONResponse(status_code=BAD_REQUEST, content={"error": e.__class__.__name__})
        client_out = DocumentResponse(**ent.__dict__).model_dump()
        return JSONResponse(status_code=201, content=client_out)
