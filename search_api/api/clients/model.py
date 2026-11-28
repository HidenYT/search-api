from datetime import datetime

from pydantic import BaseModel


class ClientRequest(BaseModel):
    first_name: str
    last_name: str
    email: str
    description: str | None = None
    social_links: list[str] = []


class ClientResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
    description: str | None = None
    social_links: list[str] = []


class DocumentRequest(BaseModel):
    title: str
    content: str


class DocumentResponse(BaseModel):
    id: str
    client_id: str
    title: str
    content: str
    created_at: datetime
