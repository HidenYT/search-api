import logging
from http.client import BAD_REQUEST

from fastapi import HTTPException

from search_api.api.model import ClientResponse, DocumentResponse
from search_api.api.search.model import SearchResultResponse
from search_api.entity import SearchEntityType
from search_api.search.abstract import ISearcher
from search_api.search.model import SearchRequest, SearchResult


logger = logging.getLogger(__name__)


class SearchHandler:
    def __init__(self, searcher: ISearcher) -> None:
        self._searcher = searcher

    async def search(self, q: str) -> list[SearchResultResponse]:
        if not q.strip():
            raise HTTPException(status_code=BAD_REQUEST, detail="Query must contain at least one non-whitespace character")
        results = await self._searcher.search(SearchRequest(text=q))
        logger.info("Found %d results", len(results))
        return [self._to_response(result) for result in results]

    @staticmethod
    def _to_response(result: SearchResult) -> SearchResultResponse:
        entity: ClientResponse | DocumentResponse
        if result.entity_type == SearchEntityType.CLIENT:
            entity = ClientResponse(**result.entity.__dict__)
        else:
            entity = DocumentResponse(**result.entity.__dict__)
        return SearchResultResponse(entity_type=result.entity_type, entity=entity)
