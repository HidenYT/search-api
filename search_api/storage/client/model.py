from dataclasses import dataclass, field


@dataclass
class CreateClientRequest:
    first_name: str
    last_name: str
    email: str
    description: str | None = field(default=None)
    social_links: list[str] = field(default_factory=list)
