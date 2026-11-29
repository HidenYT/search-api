from sqlalchemy import Exists, Select, exists, func, or_, select

from search_api.db.core.entities import Client
from search_api.search.substr.abstract import IMatchSearchQueryBuilder


class MatchSearchQueryBuilder(IMatchSearchQueryBuilder[Client]):
    def build(self, text: str) -> Select[Client]:
        
        return select(Client).where(
            or_(
                Client.first_name.icontains(text, autoescape=True),
                Client.last_name.icontains(text, autoescape=True),
                Client.email.icontains(text, autoescape=True),
                Client.description.icontains(text, autoescape=True),
                self._build_social_links_part(text),
            )
        )

    @staticmethod
    def _build_social_links_part(text) -> Exists:
        social_links = (
            func.unnest(Client.social_links)
            .table_valued("unnest")
            .render_derived()
        )
        return exists(
            select(1)
            .select_from(social_links)
            .where(social_links.c.unnest.icontains(text, autoescape=True))
        )