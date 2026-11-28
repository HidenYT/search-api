from pydantic_settings import BaseSettings, SettingsConfigDict


class OllamaSettings(BaseSettings):
    url: str = "http://localhost:11434"
    timeout: float = 120
    embedder_model: str = "qwen3-embedding:0.6b"
    keep_alive: str = "10m"

    model_config = SettingsConfigDict(env_prefix="OLLAMA_")
