from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum


@dataclass
class Client:
    id: str
    first_name: str
    last_name: str
    email: str
    description: str | None = field(default=None)
    social_links: list[str] = field(default_factory=list)


@dataclass
class Document:
    id: str
    client_id: str
    title: str
    content: str
    created_at: datetime


class SearchEntityType(StrEnum):
    CLIENT = "client"
    DOCUMENT = "document"
