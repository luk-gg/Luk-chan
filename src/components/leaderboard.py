from asyncio import Lock
from contextlib import suppress

from discord import Embed, HTTPException, Interaction, Message, ui

from src._constants import LeaderboardRankingType
from src._utils import datetime_now
from src.db.leaderboard import LeaderboardDatabase
from src.embeds.leaderboard.leaderboard_controller import LeaderboardEmbedController


class LeaderboardView(ui.View):
    page_size = 10

    def __init__(
        self,
        database: LeaderboardDatabase,
        ranking_type: LeaderboardRankingType,
        *,
        owner_id: int,
    ) -> None:
        super().__init__()
        self.database = database
        self.ranking_type: LeaderboardRankingType = ranking_type
        self.month = datetime_now().strftime("%Y-%m")
        self.owner_id = owner_id
        self.page = 0
        self.message: Message | None = None
        self.lock = Lock()

    async def send(self, interaction: Interaction) -> None:
        embed, has_next_page = await self.load_page(0)
        if embed is None:
            await interaction.edit_original_response(
                content="No data available for the leaderboard.",
            )
            return

        self.message = await interaction.edit_original_response(
            embed=embed,
            view=self if has_next_page else None,
        )

    async def interaction_check(self, interaction: Interaction) -> bool:
        if interaction.user.id == self.owner_id:
            return True

        await interaction.response.send_message(
            "Only the person who ran /leaderboard top can change pages.",
            ephemeral=True,
        )
        return False

    async def load_page(self, page: int) -> tuple[Embed | None, bool]:
        offset = page * self.page_size
        users = await self.database.get_top_users(
            limit=self.page_size + 1,
            _type=self.ranking_type,
            offset=offset,
            month=self.month,
        )
        if not users:
            return None, False

        embed = LeaderboardEmbedController.ranking_page(
            users[: self.page_size],
            self.ranking_type,
            page_number=page + 1,
            first_position=offset + 1,
            month=self.month,
        )
        return embed, len(users) > self.page_size

    async def _navigate(
        self,
        interaction: Interaction,
        button: ui.Button["LeaderboardView"],
        step: int,
    ) -> None:
        await interaction.response.defer()
        async with self.lock:
            if button.disabled or self.is_finished():
                return

            page = self.page + step
            embed, has_next_page = await self.load_page(page)
            if embed is None:
                await interaction.followup.send(
                    "This leaderboard page is no longer available.",
                    ephemeral=True,
                )
                return

            previous_disabled = self.previous_page.disabled
            next_disabled = self.next_page.disabled
            self.previous_page.disabled = page == 0
            self.next_page.disabled = not has_next_page
            try:
                await interaction.edit_original_response(embed=embed, view=self)
            except HTTPException:
                self.previous_page.disabled = previous_disabled
                self.next_page.disabled = next_disabled
                raise
            self.page = page

    @ui.button(label="Previous", disabled=True)
    async def previous_page(
        self,
        interaction: Interaction,
        button: ui.Button["LeaderboardView"],
    ) -> None:
        await self._navigate(interaction, button, -1)

    @ui.button(label="Next")
    async def next_page(
        self,
        interaction: Interaction,
        button: ui.Button["LeaderboardView"],
    ) -> None:
        await self._navigate(interaction, button, 1)

    async def on_timeout(self) -> None:
        async with self.lock:
            if self.message is not None:
                with suppress(HTTPException):
                    await self.message.edit(view=None)
