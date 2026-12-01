import logging

from psycopg.errors import UniqueViolation
from sqlalchemy.exc import IntegrityError

from search_api.db.core.entities import Client as DBClient
from search_api.db.core.entities import SoicalLink
from search_api.db.core.utils import get_session
from search_api.entity import Client
from search_api.storage.client.abstract import IClientStorage
from search_api.storage.client.model import CreateClientRequest
from search_api.storage.errors import EntityIntegrityError


logger = logging.getLogger(__name__)


class ClientStorage(IClientStorage):
    async def create_client(self, request: CreateClientRequest) -> Client:
        db_client = DBClient(
            first_name=request.first_name,
            last_name=request.last_name,
            email=request.email,
            description=request.description,
        )
        try:
            async with get_session() as session:
                session.add(db_client)
                for social_link in request.social_links:
                    session.add(SoicalLink(client=db_client, value=social_link))
                await session.commit()
                await session.refresh(db_client)
        except IntegrityError as e:
            if isinstance(e.orig, UniqueViolation):
                raise EntityIntegrityError("Client email is already used")
            raise EntityIntegrityError("IntegrityError while creating user")
        logger.info("Created client with id %s", db_client.id)
        return Client(id=db_client.id, **request.__dict__)
