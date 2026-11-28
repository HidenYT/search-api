from abc import ABC, abstractmethod


class IEntityCreator[I, O](ABC):
    @abstractmethod
    async def create_entity(self, in_: I) -> O:
        pass