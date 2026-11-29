from http.client import BAD_REQUEST

from fastapi import HTTPException

from search_api.search.abstract import ISearcher
from search_api.search.model import SearchRequest, SearchResult


class SearchHandler:
    def __init__(self, searcher: ISearcher) -> None:
        self._searcher = searcher

    async def search(self, q: str) -> list[SearchResult]:
        if not q.strip():
            raise HTTPException(status_code=BAD_REQUEST, detail="Query must contain at least one non-whitespace character")
        return await self._searcher.search(SearchRequest(text=q))
