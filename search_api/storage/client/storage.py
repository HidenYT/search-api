from sqlalchemy.exc import IntegrityError

from search_api.db.core.entities import Client as DBClient
from search_api.db.core.utils import get_session
from search_api.entity import Client
from search_api.storage.client.abstract import IClientStorage
from search_api.storage.client.model import CreateClientRequest
from search_api.storage.errors import EntityIntegrityError


class ClientStorage(IClientStorage):
    async def create_client(self, request: CreateClientRequest) -> Client:
        db_client = DBClient(**request.__dict__)
        try:
            async with get_session() as session:
                session.add(db_client)
                await session.commit()
                await session.refresh(db_client)
        except IntegrityError:
            raise EntityIntegrityError("IntegrityError")
        return Client(id=db_client.id, **request.__dict__)
