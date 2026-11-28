from abc import ABC, abstractmethod
from typing import Sequence


class IEmbedder(ABC):
    @abstractmethod
    async def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        pass
