
import asyncio
import os
import logging

from qdrant_client import AsyncQdrantClient, QdrantClient, models

from search_api.db.vector.qdrant.config import QdrantSettings

logging.basicConfig(level=logging.INFO)


def main():
    config = QdrantSettings()

    client = QdrantClient(url=config.url)

    collections = client.get_collections()

    exists = any(
        collection.name == config.collection
        for collection in collections.collections
    )

    if exists:
        logging.info("Collection already exists")
        return

    client.create_collection(
        collection_name=config.collection,
        vectors_config=models.VectorParams(
            size=config.vector_sz,
            distance=models.Distance.COSINE
        )
    )

    logging.info("Collection created successfully")


if __name__ == "__main__":
    main()
