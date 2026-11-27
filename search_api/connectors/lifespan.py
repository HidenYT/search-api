from typing import TYPE_CHECKING

from search_api.db.core.config import DBSettings
from search_api.db.core.utils import close_db, init_db
if TYPE_CHECKING:
    from search_api.connectors.app import SearchAPI


class SearchApiLifespan:
    def __init__(self, db_settings: DBSettings) -> None:
        self._db_settings = db_settings

    def __call__(self, api: "SearchAPI"):
        return self

    async def __aenter__(self):
        init_db(self._db_settings)

    async def __aexit__(self, exc_type, exc, tb):
        await close_db()        