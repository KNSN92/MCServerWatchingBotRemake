from discord import Interaction, app_commands, Client
from discord.ext import tasks

from typing import Literal, Optional

import mc_server_handler
from mc_player_cache import instance as player_cache
from settings import instance

import datetime as dt
import asyncio

_ANONYMOUS_UUID_ = "00000000-0000-0000-0000-000000000000"

_WATCH_INTERVAL_ = 5


class WatchCommand(app_commands.Group):
    def __init__(self, name: str, client: Client):
        super().__init__(name=name)

        self.over_twelve_flag: bool = False
        self.server_closing_flag: bool = False

        self.last_players: Optional[list[str]] = None

        self.last_anonymous_players: Optional[int] = None

        self.send_channel: Optional[Channel] = None

        self.client = client

        self.watching: bool = False

    @app_commands.command(name="do",
                          description=f"{_WATCH_INTERVAL_}秒毎に現在監視しているサーバーに入退出したプレイヤーを表示します。")
    async def do(self, ctx: Interaction, start_or_stop: Literal["start", "stop"]):
        is_start = start_or_stop == "start"
        if not mc_server_handler.instance.has_server():
            await ctx.response.send_message("サーバーアドレスが違うようです。監視を開始できません。")
            return
        await ctx.response.defer()
        if self.watching and is_start:
            if self.send_channel != ctx.channel:
                await ctx.followup.send(
                    "既に監視中です。このチャンネルに監視内容を出力するようにしたいのであれば、一旦/mc_watch stop で停止して再度起動して下さい。")
            else:
                await ctx.followup.send("既に監視中です。")
            return
        if not (self.watching or is_start):
            await ctx.followup.send("現在監視していません。")
            return

        self.over_twelve_flag = False
        self.server_closing_flag = False

        self.last_players = None

        if is_start:
            self.send_channel = ctx.channel
            await ctx.followup.send("監視を開始します。")
            self.watch.start()
        else:
            self.send_channel = None
            await ctx.followup.send("監視を停止します。")
            self.watch.stop()
        self.watching = is_start

    @tasks.loop(seconds=_WATCH_INTERVAL_)
    async def watch(self):

        if not mc_server_handler.instance.has_server():
            await ctx.response.send_message("無効なサーバーアドレスへの変更を検知。監視を終了します。")
            self.watch.stop()
            self.watching = False
            return

        if not mc_server_handler.instance.is_open_server():
            if self.server_closing_flag:
                return
            message = "サーバーが閉じているようです。開くまで待機します。"
            if self.last_players is not None:
                leaved_players = self.last_players
                if len(leaved_players) != 0:
                    leaved_players = [await player_cache.get_decorated_name(uuid.replace("-", "")) for uuid in leaved_players]
                    message += "\nまた、サーバーが閉じた当時に入っていた以下のプレイヤーは退出したと思われます。\n"
                    message += "\n".join(leaved_players)
                    if self.last_anonymous_players is not None and self.last_anonymous_players > 0:
                        message += f"\n他、Anonymous Player が{self.last_anonymous_players}人。"
            await self.send_channel.send(message)
            self.last_players = None
            self.last_anonymous_players = None

            self.server_closing_flag = True
            return
        elif self.server_closing_flag:
            await self.send_channel.send("サーバーが開いたようです。監視を再開します。")
            self.server_closing_flag = False
            return

        if mc_server_handler.instance.players().online > 12:
            if self.over_twelve_flag:
                return
            self.last_players = None
            self.last_anonymous_players = None
            await self.send_channel.send(
                "サーバーに参加しているプレイヤーの人数が12人を超えてる事を検知。12人を下回るまで待機します。")
            self.over_twelve_flag = True
            return
        elif self.over_twelve_flag:
            await self.send_channel.send(
                "サーバーに参加しているプレイヤーの人数が12人以下になった事を検知。監視を再開します。")
            self.over_twelve_flag = False
            return

        await self.watch_all()

    async def watch_all(self):
        sample = mc_server_handler.instance.players_sample()
        if self.last_players is None:
            if sample is not None:
                self.last_players = [p.uuid for p in sample]
            else:
                self.last_players = []
        if self.last_anonymous_players is None:
            if sample is not None:
                self.last_anonymous_players = [p.uuid for p in sample].count(_ANONYMOUS_UUID_)
            else:
                self.last_anonymous_players = 0

        if sample is not None:
            current_players = [p.uuid for p in sample]
        else:
            current_players = []

        current_anonymous_players = current_players.count(_ANONYMOUS_UUID_)

        join_leave_players = list(set(current_players) ^ set(self.last_players))
        join_leave_players = [i for i in join_leave_players if i != _ANONYMOUS_UUID_]

        now = dt.datetime.now().strftime("[%H:%M:%S]")

        message = ""

        for player in join_leave_players:
            deco_name = await player_cache.get_decorated_name(player.replace("-", ""))
            if player in current_players:
                message += f"入室通知 {now} : {deco_name}が参加しました。\n"
            else:
                message += f"退出通知 {now} : {deco_name}が退出しました。\n"

        join_leave_anonymous_players = current_anonymous_players - self.last_anonymous_players

        if join_leave_anonymous_players > 0:
            message += f"入室通知 {now} : Anonymous Player が{join_leave_anonymous_players}人参加しました。\n"
        elif join_leave_anonymous_players < 0:
            message += f"退出通知 {now} : Anonymous Player が{-join_leave_anonymous_players}人退出しました。\n"

        if len(message) > 0:
            await self.send_channel.send(message)

        self.last_players = current_players
        self.last_anonymous_players = current_anonymous_players
