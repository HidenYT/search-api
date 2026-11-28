from abc import ABC, abstractmethod

from sqlalchemy import Select


class IMatchSearchQueryBuilder[T](ABC):
    @abstractmethod
    def build(self, text: str) -> Select[T]:
        pass
