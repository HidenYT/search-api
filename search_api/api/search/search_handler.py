from search_api.search.abstract import ISearcher
from search_api.search.model import SearchRequest, SearchResult


class SearchHandler:
    def __init__(self, searcher: ISearcher) -> None:
        self._searcher = searcher

    async def search(self, q: str) -> list[SearchResult]:
        return await self._searcher.search(SearchRequest(text=q))
