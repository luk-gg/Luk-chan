from typing import Any

from pymongo import AsyncMongoClient, ReturnDocument

from src._settings import config


class Database:
    _client = AsyncMongoClient[Any](config.MONGO_URI)
    _db = _client[config.MONGO_DB_NAME]

    def __init__(self, collection: str) -> None:
        self._collection = self._db[collection]

    @classmethod
    async def connect(cls) -> None:
        await cls._client.aconnect()
        await cls._client.admin.command("ping")

    @classmethod
    async def disconnect(cls) -> None:
        await cls._client.aclose()

    async def find_one(
        self,
        query: dict[str, Any],
    ) -> dict[str, Any] | None:
        return await self._collection.find_one(query)

    async def count_documents(self, query: dict[str, Any]) -> int:
        return await self._collection.count_documents(query)

    async def find_one_and_update(
        self,
        query: dict[str, Any],
        update: dict[str, Any] | list[dict[str, Any]],
        *,
        upsert: bool = False,
        return_document: bool = ReturnDocument.BEFORE,
    ) -> dict[str, Any] | None:
        return await self._collection.find_one_and_update(
            query,
            update,
            upsert=upsert,
            return_document=return_document,
        )

    async def find(
        self,
        query: dict[str, Any],
        sort: list[tuple[str, int]] | None = None,
        limit: int | None = None,
        *,
        skip: int = 0,
    ) -> list[dict[str, Any]]:
        cursor = self._collection.find(query)
        if sort:
            cursor = cursor.sort(sort)
        if skip:
            cursor = cursor.skip(skip)
        if limit is not None:
            cursor = cursor.limit(limit)

        return await cursor.to_list(length=limit)

    async def insert_one(
        self,
        document: dict[str, Any],
    ) -> None:
        await self._collection.insert_one(document)

    async def update_one(
        self,
        query: dict[str, Any],
        update: dict[str, Any] | list[dict[str, Any]],
        *,
        upsert: bool = False,
    ) -> None:
        await self._collection.update_one(query, update, upsert=upsert)

    async def delete_one(
        self,
        query: dict[str, Any],
    ) -> None:
        await self._collection.delete_one(query)

    async def insert_many(
        self,
        documents: list[dict[str, Any]],
    ) -> None:
        await self._collection.insert_many(documents)
