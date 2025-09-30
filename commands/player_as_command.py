from discord import Interaction, app_commands, Client
from discord.ext import tasks

from typing import Literal

import mc_server_handler
from aiomojang import *
from mc_player_as_name import instance as as_names

import datetime as dt
import asyncio


class PlayerAsNameCommand(app_commands.Group):

    def __init__(self, name: str):
        super().__init__(name=name)

    @app_commands.command(name="add", description="指定したプレイヤーに呼び名を設定します。")
    async def add(self, ctx: Interaction, name: str, as_name: str):

        uuid = await aio_get_uuid(name)
        if uuid is None:
            await ctx.response.send_message(f"{name}という名前のプレイヤーが見つかりませんでした。")
            return

        if as_names.contain_as_name(uuid):
            await ctx.response.send_message(
                f"{name}さんは既に呼び名が設定されています。呼び名を変更したい場合は、一旦呼び名を削除して再登録してください。")
            return
        await as_names.add_as_name(uuid, as_name)
        as_names.save()
        await ctx.response.send_message(f"{name}さんに{as_name}という呼び名を設定しました。")

    @app_commands.command(name="remove", description="指定したプレイヤーの呼び名を削除します。")
    async def remove(self, ctx: Interaction, name: str):

        uuid = await aio_get_uuid(name)
        if uuid is None:
            await ctx.response.send_message(f"{name}という名前のプレイヤーが見つかりませんでした。")
            return

        if not as_names.contain_as_name(uuid):
            await ctx.response.send_message(f"{name}さんには呼び名が登録されていません。")
            return
        as_name = as_names.get_as_name(uuid)
        as_names.remove_as_name(uuid)
        as_names.save()
        await ctx.response.send_message(f"{name}さんに付けられた{as_name}と言う呼び名を削除しました。")

    @app_commands.command(name="list", description="現在登録されている予備な(呼び名)の一覧を表示します。")
    async def list(self, ctx: Interaction):
        await ctx.response.defer()
        if as_names.get_as_name_length() <= 0:
            await ctx.followup.send("現在呼び名が付けられているプレイヤーはいません。")
            return
        list_str: str = "以下が現在呼び名が付けられているプレイヤーの一覧です。\n"
        list_str += "\n".join([f"{n}: {a}" for n, a in as_names.get_name_to_as_name_dict().items()])
        await ctx.followup.send(list_str)
