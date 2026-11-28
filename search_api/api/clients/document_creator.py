from dataclasses import dataclass

from sqlalchemy.exc import IntegrityError

from search_api.creators.abstract import IEntityCreator
from search_api.db.core.entities import Document as DBDocument
from search_api.db.core.utils import get_session
from search_api.creators.errors import EntityCreationError
from search_api.entity import Document


@dataclass
class DocumentCreatorRequest:
    client_id: str
    title: str


class DocumentCreator(IEntityCreator[DocumentCreatorRequest, Document]):
    async def create_entity(self, in_: DocumentCreatorRequest) -> Document:
        db_document = DBDocument(**in_.__dict__)
        try:
            async with get_session() as session:
                session.add(db_document)
                await session.commit()
                await session.refresh(db_document)
        except IntegrityError as e:
            raise EntityCreationError from e
        return Document(**db_document.__dict__)