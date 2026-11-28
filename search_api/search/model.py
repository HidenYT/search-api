from dataclasses import dataclass

from search_api.entity import Client, Document, SearchEntityType


@dataclass
class SearchRequest:
    text: str


@dataclass
class SearchResult:
    entity_type: SearchEntityType
    entity: Client | Document
