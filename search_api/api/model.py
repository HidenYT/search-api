from datetime import datetime
from typing import Annotated

from annotated_types import Len
from pydantic import BaseModel, EmailStr, Field


class ClientRequest(BaseModel):
    first_name: str = Field(min_length=1, max_length=30)
    last_name: str = Field(min_length=1, max_length=30)
    email: EmailStr = Field(max_length=80)
    description: str | None = Field(None, max_length=100)
    social_links: list[Annotated[str, Len(min_length=1, max_length=100)]] = []


class ClientResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
    description: str | None = None
    social_links: list[str] = []


class DocumentRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)


class DocumentResponse(BaseModel):
    id: str
    client_id: str
    title: str
    content: str
    created_at: datetime
