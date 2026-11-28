from abc import ABC, abstractmethod

from search_api.entity import Document
from search_api.storage.document.model import CreateDocumentRequest


class IDocumentStorage(ABC):
    @abstractmethod
    async def create_document(self, request: CreateDocumentRequest) -> Document:
        pass

    @abstractmethod
    async def get_documents_by_ids(self, ids: list[str]) -> list[Document]:
        pass
