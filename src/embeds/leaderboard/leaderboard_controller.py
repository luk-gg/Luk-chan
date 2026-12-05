from datetime import date, timedelta

from discord import Embed, Member, User

from src._colors import LukColors
from src._constants import LeaderboardRankingType
from src._utils import datetime_now
from src.db.leaderboard import (
    MonthlyLeaderboardEntry,
    _LeaderboardRankedEntry,  # pyright: ignore[reportPrivateUsage]
)


class LeaderboardEmbedController:
    @staticmethod
    def ranking_page(
        users: list[_LeaderboardRankedEntry],
        ranking_type: LeaderboardRankingType,
        *,
        page_number: int,
        first_position: int,
        month: str,
    ) -> Embed:
        title = f"Leaderboard by {ranking_type}"
        if ranking_type == "month":
            title = f"Monthly leaderboard ({month})"
        elif ranking_type == "account_age":
            title = "Leaderboard by Discord account age"
        elif ranking_type == "server_age":
            title = "Leaderboard by time in the server"

        today = datetime_now().date()
        lines: list[str] = []
        for position, user in enumerate(users, start=first_position):
            if ranking_type == "month":
                value = f"{user.monthly[month].message:,} messages"
            elif ranking_type in ("account_age", "server_age"):
                since = (
                    user.discord_account_date
                    if ranking_type == "account_age"
                    else user.server_join_date
                )
                value = (
                    LeaderboardEmbedController._format_age(since.date(), today)
                    if since is not None
                    else "Unknown"
                )
            else:
                total = user.message if ranking_type == "messages" else user.char
                value = f"{total:,} {ranking_type}"
            lines.append(f"**{position}.** <@{user.user_id}> - {value}")

        embed = Embed(
            title=title,
            description="\n".join(lines),
            colour=LukColors.primary_blue,
        )
        embed.set_footer(text=f"Page {page_number}")
        return embed

    @staticmethod
    def user_stats(
        user: Member | User,
        user_data: _LeaderboardRankedEntry,
    ) -> Embed:
        now = datetime_now()
        activity_points = user_data.monthly.get(
            now.strftime("%Y-%m"),
            MonthlyLeaderboardEntry(message=0, char=0, rank_message=0, rank_char=0),
        )
        joined_at = user_data.server_join_date
        created_at = user_data.discord_account_date or user.created_at
        join_date = "Unknown"
        account_age = LeaderboardEmbedController._format_age(
            created_at.date(),
            now.date(),
        )
        if joined_at is not None:
            join_date = f"{joined_at:%B} {joined_at.day}, {joined_at:%Y}"

        rank_suffix = LeaderboardEmbedController._rank_suffix
        embed = Embed(
            title=f"{user.display_name}'s stats",
            description=(
                f"- {now.strftime('%B %Y')} activity points: "
                f"{activity_points.message:,}{rank_suffix(activity_points.rank_message)}\n"
                f"- Total messages sent: {user_data.message:,}"
                f"{rank_suffix(user_data.rank_message)}\n"
                f"- Total characters sent: {user_data.char:,}"
                f"{rank_suffix(user_data.rank_char)}\n"
                f"- Server join date: {join_date}"
                f"{rank_suffix(user_data.rank_server_join_date)}\n"
                f"- Discord account age: {account_age}"
                f"{rank_suffix(user_data.rank_discord_account_date)}"
            ),
            colour=LukColors.primary_blue,
        )
        embed.set_thumbnail(url=user.display_avatar.url)
        return embed

    @staticmethod
    def _rank_suffix(rank: int | None) -> str:
        return f" (#{rank:,})" if rank else ""

    @staticmethod
    def _format_age(since: date, today: date) -> str:
        years = today.year - since.year
        day_offset = timedelta(days=since.day - 1)
        anniversary = date(today.year, since.month, 1) + day_offset
        if anniversary > today:
            years -= 1
            anniversary = date(today.year - 1, since.month, 1) + day_offset

        days = (today - anniversary).days
        day_text = f"{days} {'day' if days == 1 else 'days'}"
        if years == 0:
            return day_text
        year_text = f"{years} {'year' if years == 1 else 'years'}"
        return f"{year_text}, {day_text}" if days else year_text
