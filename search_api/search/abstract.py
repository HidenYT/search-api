from abc import ABC, abstractmethod

from search_api.search.model import SearchRequest, SearchResult


class ISearcher(ABC):
    @abstractmethod
    async def search(self, request: SearchRequest) -> list[SearchResult]:
        pass
