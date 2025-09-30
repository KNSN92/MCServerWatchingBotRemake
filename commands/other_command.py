from discord import Interaction, app_commands, Client, File
from settings import instance
from mc_player_cache import instance as player_cache
from mc_player_as_name import instance as as_names
import mc_server_handler

from io import BytesIO

import datetime as dt


@app_commands.command(name="mc_reload", description="botの設定を再読み込みします。基本このコマンドを使う必要はありません。")
async def mc_reload(ctx: Interaction):
    instance.load_from_jsonfile()
    if len(instance.address) > 0:
        mc_server_handler.instance.set_server(instance.address)
    await ctx.response.send_message("設定を再読み込みしました。")


@app_commands.command(name="mc_save", description="読み込まれているbotの設定を保存します。基本このコマンドを使う必要はありません。")
async def mc_save(ctx: Interaction):
    instance.save_to_jsonfile()
    await ctx.response.send_message("設定を保存しました。")


@app_commands.command(name="mc_update_cache", description="プレイヤーのキャッシュを更新します。")
async def mc_update_cache(ctx: Interaction):
    await ctx.response.defer()
    print("Cache update start at " + dt.datetime.now().strftime("[%Y/%m/%d] [%H:%M:%S]"))
    await player_cache.update()
    await as_names.update()
    print("Cache updated at " + dt.datetime.now().strftime("[%Y/%m/%d] [%H:%M:%S]"))
    await ctx.followup.send("キャッシュを更新しました。")


@app_commands.command(
    name="mc_show_cache",
    description="プレイヤーのキャッシュをファイルとして表示します。これはこれまでに監視している鯖に参加した全てのプレイヤー名の表示と同等です。"
)
async def mc_show_cache(ctx: Interaction):
    await ctx.response.defer()
    file_content = "\n".join([f"{n}({u})" for u, n in player_cache.uuid2name_cache.items()])
    with BytesIO() as text_file:
        text_file.write(file_content.encode())
        text_file.seek(0)
        await ctx.followup.send("==以下がキャッシュに保存されたプレイヤー名一覧です。==", file=File(fp=text_file, filename="cache.txt"))
