from sqlalchemy import Select, String, func, or_, select

from search_api.db.core.entities import Client
from search_api.search.substr.abstract import IMatchSearchQueryBuilder


class MatchSearchQueryBuilder(IMatchSearchQueryBuilder[Client]):
    def build(self, text: str) -> Select[Client]:
        pattern = f"%{text}%"

        return select(Client).where(
            or_(
                Client.first_name.ilike(pattern),
                Client.last_name.ilike(pattern),
                Client.email.ilike(pattern),
                Client.description.ilike(pattern),
                func.cast(Client.social_links, String).ilike(pattern),
            )
        )
