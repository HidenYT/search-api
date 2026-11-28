from search_api.db.core.entities import Client
from search_api.db.core.utils import get_session
from search_api.search.abstract import ISearcher
from search_api.search.substr.abstract import IMatchSearchQueryBuilder
from search_api.search.model import SearchEntityType, SearchRequest, SearchResult


class SubstrSearcher(ISearcher):
    def __init__(self, query_builder: IMatchSearchQueryBuilder[Client]):
        self._query_builder = query_builder

    async def search(self, request: SearchRequest) -> list[SearchResult]:
        query = self._query_builder.build(request.text)
        async with get_session() as session:
            result = await session.execute(query)
        return [
            SearchResult(entity_type=SearchEntityType.CLIENT, entity_id=client.id)
            for client in result.scalars().all()
        ]
