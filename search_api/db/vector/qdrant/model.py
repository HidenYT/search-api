import datetime as dt

from pydantic import BaseModel, Field


class DocumentPayload(BaseModel):
    client_id: str
    title: str
    content: str
    created_at: dt.datetime = Field(default_factory=lambda: dt.datetime.now(dt.timezone.utc))
