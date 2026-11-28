from sqlalchemy.exc import IntegrityError

from search_api.creators.abstract import IEntityCreator
from search_api.api.clients.model import ClientRequest
from search_api.db.core.entities import Client as DBClient
from search_api.db.core.utils import get_session
from search_api.creators.errors import EntityCreationError
from search_api.entity import Client


class ClientCreator(IEntityCreator[ClientRequest, Client]):
    async def create_entity(self, in_: ClientRequest) -> Client:
        db_client = DBClient(**in_.model_dump())
        try:
            async with get_session() as session:
                session.add(db_client)
                await session.commit()
                await session.refresh(db_client)
        except IntegrityError as e:
            raise EntityCreationError from e
        return Client(**db_client.__dict__)