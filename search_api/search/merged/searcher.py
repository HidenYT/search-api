import asyncio
import logging

from search_api.search.abstract import ISearcher
from search_api.search.model import SearchRequest, SearchResult


logger = logging.getLogger(__name__)


class MergedSearcher(ISearcher):
    def __init__(self, *searchers: ISearcher) -> None:
        self._searchers = searchers

    async def search(self, request: SearchRequest) -> list[SearchResult]:
        results_per_searcher = await asyncio.gather(
            *[searcher.search(request) for searcher in self._searchers],
            return_exceptions=True,
        )
        merged_results: list[SearchResult] = []
        for results in results_per_searcher:
            if isinstance(results, BaseException):
                logger.error("Searcher raised an exception, skipping its results", exc_info=results)
                continue
            merged_results.extend(results)
        return merged_results
