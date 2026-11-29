from datetime import datetime

import pytest
from search_api.entity import Client, Document, SearchEntityType
from search_api.search.abstract import ISearcher
from search_api.search.merged.searcher import MergedSearcher
from search_api.search.model import SearchRequest, SearchResult


class AppleSearcher(ISearcher):
    async def search(self, request: SearchRequest) -> list[SearchResult]:
        if "apple" in request.text.strip().lower():
            return [
                SearchResult(
                    entity_type=SearchEntityType.CLIENT,
                    entity=Client(
                        id="client-1",
                        first_name="Apple",
                        last_name="Client",
                        email="apple@example.com",
                        description="Apple lover",
                        social_links=[],
                    ),
                )
            ]
        return []


class BananaSearcher(ISearcher):
    async def search(self, request: SearchRequest) -> list[SearchResult]:
        if "banana" in request.text.strip().lower():
            return [
                SearchResult(
                    entity_type=SearchEntityType.DOCUMENT,
                    entity=Document(
                        id="doc-1",
                        client_id="client-1",
                        title="Banana document",
                        content="Yellow fruit",
                        created_at=datetime(2024, 1, 1, 0, 0, 0),
                    ),
                )
            ]
        return []


class FailingSearcher(ISearcher):
    async def search(self, request: SearchRequest) -> list[SearchResult]:
        raise RuntimeError("searcher failed")


@pytest.fixture
def apple_searcher() -> ISearcher:
    return AppleSearcher()


@pytest.fixture
def banana_searcher() -> ISearcher:
    return BananaSearcher()


@pytest.fixture
def failing_searcher() -> ISearcher:
    return FailingSearcher()


@pytest.fixture
def merged_searcher(apple_searcher: ISearcher, banana_searcher: ISearcher) -> MergedSearcher:
    return MergedSearcher(apple_searcher, banana_searcher)


@pytest.fixture
def merged_searcher_with_failure(
    failing_searcher: ISearcher, banana_searcher: ISearcher
) -> MergedSearcher:
    return MergedSearcher(failing_searcher, banana_searcher)


@pytest.mark.asyncio
class TestMergedSearcher:
    async def test_returns_result_from_first_searcher_when_query_matches_it(
        self, merged_searcher: MergedSearcher
    ) -> None:
        results = await merged_searcher.search(SearchRequest(text="apple"))

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.CLIENT
        assert results[0].entity.first_name == "Apple"
        assert results[0].entity.email == "apple@example.com"

    async def test_returns_result_from_second_searcher_when_query_matches_it(
        self, merged_searcher: MergedSearcher
    ) -> None:
        results = await merged_searcher.search(SearchRequest(text="banana"))

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.DOCUMENT
        assert results[0].entity.title == "Banana document"

    async def test_returns_empty_when_no_searcher_matches(self, merged_searcher: MergedSearcher) -> None:
        results = await merged_searcher.search(SearchRequest(text="cherry"))

        assert results == []

    async def test_merges_results_from_both_searchers(self, merged_searcher: MergedSearcher) -> None:
        results = await merged_searcher.search(SearchRequest(text="apple banana"))

        assert len(results) == 2
        entity_types = {r.entity_type for r in results}
        assert SearchEntityType.CLIENT in entity_types
        assert SearchEntityType.DOCUMENT in entity_types

    async def test_returns_results_from_working_searcher_when_one_fails(
        self, merged_searcher_with_failure: MergedSearcher
    ) -> None:
        results = await merged_searcher_with_failure.search(SearchRequest(text="banana"))

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.DOCUMENT
        assert results[0].entity.title == "Banana document"

    async def test_returns_empty_when_all_searchers_fail(
        self, failing_searcher: ISearcher
    ) -> None:
        searcher = MergedSearcher(failing_searcher, failing_searcher)

        results = await searcher.search(SearchRequest(text="anything"))

        assert results == []
