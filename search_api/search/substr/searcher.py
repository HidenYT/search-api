from search_api.db.core.entities import Client as DBClient
from search_api.db.core.utils import get_session
from search_api.entity import Client
from search_api.search.abstract import ISearcher
from search_api.search.model import SearchEntityType, SearchRequest, SearchResult
from search_api.search.substr.abstract import IMatchSearchQueryBuilder


class SubstrSearcher(ISearcher):
    def __init__(self, query_builder: IMatchSearchQueryBuilder[DBClient]):
        self._query_builder = query_builder

    async def search(self, request: SearchRequest) -> list[SearchResult]:
        query = self._query_builder.build(request.text)
        async with get_session() as session:
            result = await session.execute(query)
        return [
            SearchResult(
                entity_type=SearchEntityType.CLIENT,
                entity=Client(
                    id=client.id,
                    first_name=client.first_name,
                    last_name=client.last_name,
                    email=client.email,
                    description=client.description,
                    social_links=[link.value for link in client.social_links],
                )
            )
            for client in result.scalars().all()
        ]
