from abc import ABC, abstractmethod

from search_api.entity import Client
from search_api.storage.client.model import CreateClientRequest


class IClientStorage(ABC):
    @abstractmethod
    async def create_client(self, request: CreateClientRequest) -> Client:
        pass
