from pydantic import BaseModel


class ClientModel(BaseModel):
    first_name: str
    last_name: str
    email: str
    description: str | None = None
    social_links: list[str] | None = None


class Document(BaseModel):
    title: str
    content: str