from datetime import datetime

from pydantic import BaseModel, Field


class DocumentPayload(BaseModel):
    client_id: str
    title: str
    content: str
    created_at: datetime = Field(default_factory=datetime.now)
