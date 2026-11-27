from fastapi import Response

from search_api.api.clients.entity import Document


class ClientDocumentsHandler:
    async def add_document(self, client_id: int, document: Document) -> Response:
        return Response(status_code=201)
