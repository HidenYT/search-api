from pydantic_settings import BaseSettings, SettingsConfigDict


class SemanticSearcherSettings(BaseSettings):
    threshold: float = 0.8

    model_config = SettingsConfigDict(env_prefix="SEMANTIC_SEARCHER_")
