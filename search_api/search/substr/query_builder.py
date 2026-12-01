from sqlalchemy import Exists, Select, exists, or_, select
from sqlalchemy.orm import selectinload

from search_api.db.core.entities import Client, SoicalLink
from search_api.search.substr.abstract import IMatchSearchQueryBuilder


class MatchSearchQueryBuilder(IMatchSearchQueryBuilder[Client]):
    def build(self, text: str) -> Select[Client]:
        return (
            select(Client)
            .options(selectinload(Client.social_links)).where(
                or_(
                    Client.first_name.icontains(text, autoescape=True),
                    Client.last_name.icontains(text, autoescape=True),
                    Client.email.icontains(text, autoescape=True),
                    Client.description.icontains(text, autoescape=True),
                    self._build_social_links_part(text),
                )
            )
        )

    @staticmethod
    def _build_social_links_part(text) -> Exists:
        return exists(
            select(1)
            .select_from(SoicalLink)
            .where(
                SoicalLink.client_id == Client.id,
                SoicalLink.value.icontains(text, autoescape=True)
            )
        )
