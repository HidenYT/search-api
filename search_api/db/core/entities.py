from uuid import uuid4

from sqlalchemy import ARRAY, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from search_api.db.core.base import Base


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[str] = mapped_column(primary_key=True, default=uuid4)
    first_name: Mapped[str] = mapped_column(String(255), nullable=False)
    last_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    social_links: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False)
