from abc import ABC, abstractmethod

from qdrant_client.grpc import SearchResponse

from search_api.search.model import SearchRequest, SearchResult


class ISearcher(ABC):
    @abstractmethod
    def search(self, request: SearchRequest) -> list[SearchResult]:
        pass
