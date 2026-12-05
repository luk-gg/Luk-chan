from typing import cast

from discord import (
    AllowedMentions,
    Interaction,
    Member,
    Message,
    app_commands,
    utils,
)
from discord.ext import commands

from src._constants import LeaderboardRankingType
from src._settings import config
from src.components.leaderboard import LeaderboardView
from src.db.leaderboard import LeaderboardDatabase
from src.embeds.leaderboard.leaderboard_controller import LeaderboardEmbedController


class LeaderboardCog(commands.Cog):
    leaderboard_group = app_commands.Group(
        name="leaderboard",
        description="Commands related to leaderboard.",
        guild_only=True,
        guild_ids=[config.GUILD_ID],
    )

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.leaderboard_db = LeaderboardDatabase()

    @commands.Cog.listener("on_message")
    async def on_message(self, message: Message) -> None:
        author = message.author
        if author.bot or (
            not message.content
            or message.content.isspace()
            or message.content.startswith(("!", "/", "?"))
            or len(message.content) < config.MIN_MESSAGE_LENGTH
        ):
            return

        joined_at = (
            author.joined_at
            if isinstance(author, Member) and author.guild.id == config.GUILD_ID
            else None
        )
        await self.leaderboard_db.update_user(
            user_id=str(author.id),
            message=utils.remove_markdown(message.clean_content).strip(),
            date=message.created_at,
            server_join_date=joined_at,
            discord_account_date=author.created_at,
        )

    @leaderboard_group.command(
        name="user",
        description="Shows a user's position in the message leaderboard.",
    )
    @app_commands.describe(member="The member to check the leaderboard position for.")
    async def leaderboard_user(
        self,
        interaction: Interaction,
        member: Member | None = None,
    ) -> None:
        user = member or cast("Member", interaction.user)

        if user.bot:
            await interaction.response.send_message(
                "Bots are not included in the leaderboard.",
                ephemeral=True,
            )
            return

        await interaction.response.defer()

        user_data = await self.leaderboard_db.get_user(
            str(user.id),
            register=True,
            server_join_date=user.joined_at,
            discord_account_date=user.created_at,
        )

        if not user_data:
            await interaction.edit_original_response(
                content=f"{user} has no messages.",
            )
            return

        await interaction.edit_original_response(
            embed=LeaderboardEmbedController.user_stats(user, user_data),
            allowed_mentions=AllowedMentions.none(),
        )

    @leaderboard_group.command(
        name="top",
        description="Shows the top users in the message leaderboard.",
    )
    @app_commands.describe(
        _type="Rank by messages, characters, monthly messages, account age, or tenure.",
    )
    @app_commands.rename(_type="type")
    async def leaderboard_top(
        self,
        interaction: Interaction,
        _type: LeaderboardRankingType = "messages",
    ) -> None:
        await interaction.response.defer()

        view = LeaderboardView(
            self.leaderboard_db,
            _type,
            owner_id=interaction.user.id,
        )
        await view.send(interaction)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(LeaderboardCog(bot=bot))
