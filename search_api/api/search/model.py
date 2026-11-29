from pydantic import BaseModel

from search_api.api.model import ClientResponse, DocumentResponse
from search_api.entity import SearchEntityType


class SearchResultResponse(BaseModel):
    entity_type: SearchEntityType
    entity: ClientResponse | DocumentResponse
