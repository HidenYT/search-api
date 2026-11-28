from typing import Sequence

from ollama import AsyncClient

from search_api.llm.abstract import IEmbedder
from search_api.llm.ollama.settings import OllamaSettings


class OllamaEmbedder(IEmbedder):
    def __init__(self, client: AsyncClient, settings: OllamaSettings):
        self._client = client
        self._model = settings.embedder_model
        self._keep_alive = settings.keep_alive

    async def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        if not texts:
            return []

        response = await self._client.embed(
            model=self._model,
            input=texts,
            truncate=False,
            keep_alive=self._keep_alive
        )

        return response.embeddings
