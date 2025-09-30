from discord import Interaction, app_commands

from typing import Optional

import mc_server_handler
from settings import instance
from mc_player_cache import instance as player_cache

_ANONYMOUS_UUID_ = "00000000-0000-0000-0000-000000000000"


@app_commands.command(name="mcstatus",
                      description="現在監視しているサーバーの基本的な情報を出力します。プレイヤーの情報は/mcplayersコマンドをご利用下さい。")
async def mc_server_status(ctx: Interaction):
    if not mc_server_handler.instance.has_server():
        await ctx.response.send_message("サーバーアドレスが違うようです。確認し直して下さい。")
        return
    if not mc_server_handler.instance.is_open_server():
        await ctx.response.send_message("サーバーが閉じているようです。")
        return
    await ctx.response.defer()
    status = mc_server_handler.instance.status()
    players = mc_server_handler.instance.players()
    res_str: str = "以下が監視中のサーバーの基本情報です。\n"
    res_str += f"サーバーのバージョン: {status.version.name}\n"
    res_str += f"最大参加可能人数{players.max}人\n"
    res_str += f"レイテンシ(約): {str(int(status.latency))}ms\n"
    res_str += f"説明: {status.description}"
    await ctx.followup.send(res_str)


@app_commands.command(name="mcplayers",
                      description="現在監視している鯖に参加しているプレイヤーの人数と名前を出力します。ですが、プレイヤーの名前は取得できる人数が限られてる場合があります。")
async def mc_server_players(ctx: Interaction):
    if not mc_server_handler.instance.has_server():
        await ctx.response.send_message("サーバーアドレスが違うようです。確認し直して下さい。")
        return
    if not mc_server_handler.instance.is_open_server():
        await ctx.response.send_message("サーバーが閉じているようです。")
        return
    await ctx.response.defer()
    players = mc_server_handler.instance.players()
    res_str: str = f"現在の参加人数: {players.online}人\n"
    if players.sample is not None:
        player_ids = [p.uuid for p in players.sample]
    else:
        await ctx.followup.send("現在、参加しているプレイヤーはいません。")
        return
    total_anonymous = player_ids.count(_ANONYMOUS_UUID_)
    player_ids = [i for i in player_ids if i != _ANONYMOUS_UUID_]
    res_str += "==以下が現在参加しているプレイヤーの一覧です。=="
    for player in player_ids:
        res_str += "\n" + await player_cache.get_decorated_name(player.replace("-", ""))

    if total_anonymous > 0:
        res_str += "\n" + f"他、Anonymous Playerが{total_anonymous}人います。"
    else:
        res_str += "\n" + f"現在、Anonymous Playerはいません。"

    if players.online > 12:
        res_str += "\n" + "オンラインプレイヤー数が12人以上いるため、表示されているプレイヤーは全てではありません。"
    await ctx.followup.send(res_str)
