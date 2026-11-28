from http.client import BAD_REQUEST

from fastapi import Response
from fastapi.responses import JSONResponse

from search_api.api.clients.model import DocumentRequest, DocumentResponse
from search_api.storage.document.abstract import IDocumentStorage
from search_api.storage.document.model import CreateDocumentRequest
from search_api.storage.errors import CreateEntityError
from search_api.entity import Document


class ClientDocumentsHandler:
    def __init__(self, document_storage: IDocumentStorage):
        self._document_storage = document_storage

    async def add_document(self, client_id: str, document: DocumentRequest) -> Response:
        creator_request = CreateDocumentRequest(client_id=client_id, title=document.title, content=document.content)
        try:
            ent = await self._document_storage.create_document(creator_request)
        except CreateEntityError as e:
            return JSONResponse(status_code=BAD_REQUEST, content={"error": e.__class__.__name__})
        doc_out = DocumentResponse(**ent.__dict__).model_dump(mode='json')
        return JSONResponse(status_code=201, content=doc_out)
