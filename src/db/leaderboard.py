from asyncio import gather
from datetime import datetime
from typing import Any, Self

from pydantic import BaseModel, Field
from pymongo import ReturnDocument

from src._constants import LeaderboardRankingType
from src._utils import datetime_now
from src.db._base import Database


class MonthlyLeaderboardEntry(BaseModel):
    message: int
    char: int
    rank_message: int = 0
    rank_char: int = 0


class _LeaderboardRankedEntry(BaseModel):
    user_id: str
    message: int
    char: int
    rank_message: int = 0
    rank_char: int = 0
    monthly: dict[str, MonthlyLeaderboardEntry] = Field(default_factory=dict)
    server_join_date: datetime | None = None
    discord_account_date: datetime | None = None
    rank_server_join_date: int | None = None
    rank_discord_account_date: int | None = None


class LeaderboardDatabase:
    __instance: Self | None = None

    def __new__(cls) -> Self:
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)

        return cls.__instance

    def __init__(self) -> None:
        self._db = Database("leaderboard")
        self._view = Database("leaderboard-ranked")

    async def update_user(
        self,
        user_id: str,
        message: str,
        date: datetime,
        *,
        server_join_date: datetime | None = None,
        discord_account_date: datetime | None = None,
    ) -> None:
        month = date.strftime("%Y-%m")
        characters = len(message.strip())
        increments = {
            "message": 1,
            "char": characters,
            f"monthly.{month}.message": 1,
            f"monthly.{month}.char": characters,
        }
        fields: dict[str, Any] = {
            field: {"$add": [{"$ifNull": [f"${field}", 0]}, amount]}
            for field, amount in increments.items()
        }
        if server_join_date is not None:
            fields["server_join_date"] = {
                "$ifNull": ["$server_join_date", server_join_date],
            }
        if discord_account_date is not None:
            fields["discord_account_date"] = {
                "$ifNull": ["$discord_account_date", discord_account_date],
            }

        await self._db.update_one(
            {"user_id": user_id},
            [{"$set": fields}],
            upsert=True,
        )

    async def set_leaderboard(self, leaderboard: list[dict[str, Any]]) -> None:
        await self._db.insert_many(leaderboard)

    async def get_user(
        self,
        user_id: str,
        *,
        register: bool = False,
        server_join_date: datetime | None = None,
        discord_account_date: datetime | None = None,
    ) -> _LeaderboardRankedEntry | None:
        query = {"user_id": user_id}
        stored = await self._db.find_one(query)
        if stored is None and not register:
            return None

        dates = {
            "server_join_date": server_join_date,
            "discord_account_date": discord_account_date,
        }
        missing_dates: dict[str, dict[str, list[Any]]] = {
            field: {"$ifNull": [f"${field}", value]}
            for field, value in dates.items()
            if value is not None and (stored is None or stored.get(field) is None)
        }
        if stored is None or missing_dates:
            stored = await self._db.find_one_and_update(
                query,
                [
                    {
                        "$set": {
                            "message": {"$ifNull": ["$message", 0]},
                            "char": {"$ifNull": ["$char", 0]},
                            "monthly": {"$ifNull": ["$monthly", {}]},
                            **missing_dates,
                        },
                    },
                ],
                upsert=register,
                return_document=ReturnDocument.AFTER,
            )
            if stored is None:
                return None

        ranked = await self._view.find_one(query) or {}
        entry = _LeaderboardRankedEntry.model_validate(
            {
                **stored,
                **ranked,
                "server_join_date": stored.get("server_join_date"),
                "discord_account_date": stored.get("discord_account_date"),
            },
        )
        entry.rank_server_join_date, entry.rank_discord_account_date = await gather(
            self._date_rank("server_join_date", entry.server_join_date),
            self._date_rank("discord_account_date", entry.discord_account_date),
        )
        return entry

    async def _date_rank(self, field: str, value: datetime | None) -> int | None:
        if value is None:
            return None
        return 1 + await self._db.count_documents({field: {"$lt": value}})

    async def get_top_users(
        self,
        limit: int = 10,
        _type: LeaderboardRankingType = "messages",
        *,
        offset: int = 0,
        month: str | None = None,
    ) -> list[_LeaderboardRankedEntry]:
        collection = self._view
        query: dict[str, Any] = {}
        if _type == "month":
            month = month or datetime_now().strftime("%Y-%m")
            monthly_messages = f"monthly.{month}.message"
            query = {monthly_messages: {"$gt": 0}}
            sort = [(monthly_messages, -1), ("user_id", 1)]
        elif _type in ("account_age", "server_age"):
            collection = self._db
            field = (
                "discord_account_date" if _type == "account_age" else "server_join_date"
            )
            query = {field: {"$type": "date"}}
            sort = [(field, 1), ("user_id", 1)]
        else:
            sort_key = "rank_message" if _type == "messages" else "rank_char"
            sort = [(sort_key, 1), ("user_id", 1)]

        return [
            _LeaderboardRankedEntry(**entry)
            for entry in await collection.find(
                query,
                sort=sort,
                limit=limit,
                skip=offset,
            )
        ]
