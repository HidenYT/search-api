import asyncio

from search_api.search.abstract import ISearcher
from search_api.search.model import SearchRequest, SearchResult


class MergedSearcher(ISearcher):
    def __init__(self, *searchers: ISearcher) -> None:
        self._searchers = searchers

    async def search(self, request: SearchRequest) -> list[SearchResult]:
        results_per_searcher = await asyncio.gather(
            *[searcher.search(request) for searcher in self._searchers]
        )
        merged_results: list[SearchResult] = []
        for results in results_per_searcher:
            merged_results.extend(results)
        return merged_results
