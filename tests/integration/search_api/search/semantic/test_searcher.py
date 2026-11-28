import pytest

from search_api.entity import SearchEntityType
from search_api.search.model import SearchRequest


@pytest.mark.asyncio
@pytest.mark.usefixtures("db_session", "test_client", "ensure_qdrant_collection")
class TestSemanticSearcher:
    async def test_no_similar_text(
        self,
        mocker,
        searcher,
        document_storage,
    ):
        spy = mocker.spy(document_storage, "get_documents_by_ids")

        results = await searcher.search(SearchRequest(text="absolutely unknown text"))

        assert results == []
        spy.assert_not_called()

    @pytest.mark.parametrize(
        ("texts", "vector"),
        [
            (["hello world", "goodbye world"], [1.0, 0.0, 0.0]),
            (["foo bar", "bar foo", "baz"], [0.0, 1.0, 0.0]),
        ],
    )
    async def test_multiple_texts_match(
        self,
        texts,
        vector,
        insert_document,
        searcher,
    ):
        doc_ids = []
        for text in texts:
            doc_id = await insert_document(text=text, vector=vector)
            doc_ids.append(doc_id)

        results = await searcher.search(SearchRequest(text=texts[0]))

        assert len(results) == len(texts)
        assert all(r.entity_type == SearchEntityType.DOCUMENT for r in results)
        returned_ids = {r.entity.id for r in results}
        assert returned_ids == set(doc_ids)
        for r in results:
            assert r.entity.content in texts