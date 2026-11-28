from dataclasses import dataclass


@dataclass
class CreateDocumentRequest:
    client_id: str
    title: str
    content: str

