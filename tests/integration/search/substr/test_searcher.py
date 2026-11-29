import pytest
from search_api.search.model import SearchEntityType, SearchRequest
from search_api.search.substr.query_builder import MatchSearchQueryBuilder
from search_api.search.substr.searcher import SubstrSearcher


@pytest.fixture
def searcher() -> SubstrSearcher:
    return SubstrSearcher(query_builder=MatchSearchQueryBuilder())


async def _search(searcher: SubstrSearcher, text: str):
    return await searcher.search(SearchRequest(text=text))


@pytest.mark.asyncio
@pytest.mark.usefixtures("db_session")
class TestSubstrSearcher:
    async def test_match_by_first_name(self, insert_client, searcher):
        await insert_client(
            first_name="Ivan",
            last_name="Petrov",
            email="ivan.petrov@example.com",
            description="Developer",
            social_links=[],
        )

        results = await _search(searcher, "Ivan")

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.CLIENT
        assert results[0].entity.first_name == "Ivan"

    async def test_match_by_last_name(self, insert_client, searcher):
        await insert_client(
            first_name="Petr",
            last_name="Ivanov",
            email="petr.ivanov@example.com",
            description="Designer",
            social_links=[],
        )

        results = await _search(searcher, "Ivanov")

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.CLIENT
        assert results[0].entity.last_name == "Ivanov"

    async def test_match_by_email(self, insert_client, searcher):
        await insert_client(
            first_name="User",
            last_name="Test",
            email="user@gmail.ru",
            description="Analyst",
            social_links=[],
        )

        results = await _search(searcher, "gmail.ru")

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.CLIENT
        assert results[0].entity.email == "user@gmail.ru"

    async def test_match_by_description(self, insert_client, searcher):
        await insert_client(
            first_name="Maria",
            last_name="Sidorova",
            email="maria@example.com",
            description="Second developer",
            social_links=[],
        )

        results = await _search(searcher, "developer")

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.CLIENT
        assert results[0].entity.description == "Second developer"

    async def test_match_by_social_links(self, insert_client, searcher):
        await insert_client(
            first_name="Olga",
            last_name="Kuznetsova",
            email="olga@example.com",
            description="Manager",
            social_links=["tg://user_olga", "wa.com/olga"],
        )

        results = await _search(searcher, "tg://user_olga")

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.CLIENT
        assert results[0].entity.social_links == ["tg://user_olga", "wa.com/olga"]

    async def test_match_multiple_fields_one_person(self, insert_client, searcher):
        await insert_client(
            first_name="Alice",
            last_name="Smith",
            email="alice@mail.com",
            description="Alice works here",
            social_links=["alice-profile"],
        )

        results = await _search(searcher, "alice")

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.CLIENT

    async def test_match_multiple_people(self, insert_client, searcher):
        await insert_client(
            first_name="First",
            last_name="Test",
            email="test1@example.com",
            description="test client",
            social_links=[],
        )
        await insert_client(
            first_name="Second",
            last_name="Test",
            email="test2@example.com",
            description="test client",
            social_links=[],
        )

        results = await _search(searcher, "test")

        assert len(results) == 2
        assert all(r.entity_type == SearchEntityType.CLIENT for r in results)

    async def test_case_insensitivity(self, insert_client, searcher):
        await insert_client(
            first_name="CaseMan",
            last_name="Test",
            email="case@example.com",
            description="Case check",
            social_links=[],
        )

        upper_results = await _search(searcher, "CASEMAN")
        lower_results = await _search(searcher, "caseman")

        assert len(upper_results) == 1
        assert len(lower_results) == 1
        assert upper_results[0].entity.id == lower_results[0].entity.id

    async def test_match_only_one_of_two_people(self, insert_client, searcher):
        await insert_client(
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            description="Developer",
            social_links=[],
        )
        await insert_client(
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com",
            description="Designer",
            social_links=[],
        )

        results = await _search(searcher, "Smith")

        assert len(results) == 1
        assert results[0].entity_type == SearchEntityType.CLIENT
        assert results[0].entity.first_name == "Jane"
        assert results[0].entity.last_name == "Smith"
        assert results[0].entity.email == "jane.smith@example.com"

    async def test_percent_sign_is_treated_as_literal(self, insert_client, searcher):
        await insert_client(
            first_name="Ivan",
            last_name="Petrov",
            email="ivan.petrov@example.com",
            description="100% ready",
            social_links=[],
        )
        await insert_client(
            first_name="Petr",
            last_name="Ivanov",
            email="petr.ivanov@example.com",
            description="Almost ready",
            social_links=[],
        )

        results = await _search(searcher, "100%")

        assert len(results) == 1
        assert results[0].entity.first_name == "Ivan"
        assert results[0].entity.description == "100% ready"

    async def test_percent_sign_query_does_not_match_everything(
        self, insert_client, searcher
    ):
        await insert_client(
            first_name="Ivan",
            last_name="Petrov",
            email="ivan@example.com",
            description="Developer",
            social_links=[],
        )
        await insert_client(
            first_name="Petr",
            last_name="Ivanov",
            email="petr@example.com",
            description="Designer",
            social_links=[],
        )

        results = await _search(searcher, "%")

        assert len(results) == 0

    async def test_underscore_is_treated_as_literal(self, insert_client, searcher):
        await insert_client(
            first_name="John",
            last_name="Doe",
            email="john_doe@example.com",
            description="User profile",
            social_links=[],
        )
        await insert_client(
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com",
            description="Admin profile",
            social_links=[],
        )

        results = await _search(searcher, "john_doe")

        assert len(results) == 1
        assert results[0].entity.first_name == "John"
        assert results[0].entity.email == "john_doe@example.com"

    async def test_underscore_query_does_not_match_any_character(
        self, insert_client, searcher
    ):
        await insert_client(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            description="Developer",
            social_links=[],
        )
        await insert_client(
            first_name="Jane",
            last_name="Smith",
            email="jane@example.com",
            description="Designer",
            social_links=[],
        )

        results = await _search(searcher, "_")

        assert len(results) == 0

    async def test_backslash_is_treated_as_literal(self, insert_client, searcher):
        await insert_client(
            first_name="Ivan",
            last_name="Petrov",
            email="ivan@example.com",
            description="Path: C:\\Users\\Ivan",
            social_links=[],
        )
        await insert_client(
            first_name="Petr",
            last_name="Ivanov",
            email="petr@example.com",
            description="No backslash here",
            social_links=[],
        )

        results = await _search(searcher, "\\Users\\")

        assert len(results) == 1
        assert results[0].entity.first_name == "Ivan"

    async def test_combined_special_characters_are_escaped(
        self, insert_client, searcher
    ):
        await insert_client(
            first_name="Test",
            last_name="User",
            email="test@example.com",
            description="100%_done\\ok",
            social_links=[],
        )
        await insert_client(
            first_name="Other",
            last_name="User",
            email="other@example.com",
            description="Not matching",
            social_links=[],
        )

        results = await _search(searcher, "100%_done\\ok")

        assert len(results) == 1
        assert results[0].entity.first_name == "Test"
        assert results[0].entity.description == "100%_done\\ok"

    async def test_special_char_in_social_links_is_escaped(
        self, insert_client, searcher
    ):
        await insert_client(
            first_name="Olga",
            last_name="Kuznetsova",
            email="olga@example.com",
            description="Manager",
            social_links=["tg://user_olga", "100%discount"],
        )
        await insert_client(
            first_name="Petr",
            last_name="Ivanov",
            email="petr@example.com",
            description="Developer",
            social_links=["wa.com/petr"],
        )

        results = await _search(searcher, "100%")

        assert len(results) == 1
        assert results[0].entity.first_name == "Olga"
        assert "100%discount" in results[0].entity.social_links
