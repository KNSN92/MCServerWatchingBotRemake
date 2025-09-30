import discord
from discord import Interaction, app_commands, File
from minepi import Player
from io import BytesIO

from aiomojang import *


class SkinCommand(app_commands.Group):

    def __init__(self, name: str):
        super().__init__(name=name)

    @app_commands.command(name="show_head",
                          description="指定されたプレイヤーの頭の画像を表示します。使用ライブラリのバグのせいか、一部のスキンでは正しく描画されないことがあります。")
    async def show_head(self, ctx: Interaction, player_name: str):
        await ctx.response.defer()
        player = Player(name=player_name)
        await player.initialize()
        if player.skin is None:
            await ctx.followup.send(f"{player_name}というプレイヤーが見つかりませんでした。")
            return
        await player.skin.render_head(hr=15, vr=345, ratio=30)
        with BytesIO() as img_bin:
            player.skin.head.save(img_bin, "PNG")
            img_bin.seek(0)
            await ctx.followup.send(f"{player_name}さんのプレイヤーの頭を生成しました。",
                                    file=discord.File(fp=img_bin, filename="head.png"))

    @app_commands.command(name="show_skin",
                          description="指定されたプレイヤーの全体像を表示します。使用ライブラリのバグのせいか、一部のスキンでは正しく描画されないことがあります。")
    async def show_skin(self, ctx: Interaction, player_name: str):
        await ctx.response.defer()
        player = Player(name=player_name)
        await player.initialize()
        if player.skin is None:
            await ctx.followup.send(f"{player_name}というプレイヤーが見つかりませんでした。")
            return
        await player.skin.render_skin(hr=15, vr=345, ratio=30)
        with BytesIO() as img_bin:
            player.skin.skin.save(img_bin, "PNG")
            img_bin.seek(0)
            await ctx.followup.send(f"{player_name}さんのプレイヤーの全体像を生成しました。",
                                    file=discord.File(fp=img_bin, filename="skin.png"))

    @app_commands.command(name="namemc_link",
                          description="指定されたプレイヤーのNameMCへのURLを表示します。")
    async def namemc_link(self, ctx: Interaction, player_name: str):
        try:
            uuid = await aio_get_uuid(player_name)
        except NotFound:
            await ctx.response.send_message(f"{player_name}という名前のプレイヤーが見つかりませんでした。")
            return
        if uuid is None:
            await ctx.response.send_message(f"{player_name}という名前のプレイヤーが見つかりませんでした。")
            return

        await ctx.response.send_message(f"https://ja.namemc.com/profile/{player_name}")
