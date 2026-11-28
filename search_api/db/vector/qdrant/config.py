from pydantic_settings import BaseSettings, SettingsConfigDict


class QdrantSettings(BaseSettings):
    url: str = 'http://localhost:6333'
    collection: str = 'docs'
    vector_sz: int = 1024

    model_config = SettingsConfigDict(env_prefix="QDRANT_DB_")
