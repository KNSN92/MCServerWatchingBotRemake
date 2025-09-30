from typing import Optional

import datetime as dt
import os

import discord
from discord import app_commands, Client, Intents, Interaction, File
from discord.ext import tasks

from commands.address_command import AddressCommand
from commands.mc_server_info_command import mc_server_status, mc_server_players
from commands.watch_command import WatchCommand
from commands.player_as_command import PlayerAsNameCommand
from commands.other_command import mc_reload, mc_save, mc_update_cache, mc_show_cache
from commands.skin_command import SkinCommand

import asyncio
from aioconsole import ainput

import time
from datetime import time, timedelta, timezone

from dotenv import load_dotenv

import mc_server_handler

from settings import instance

from mc_player_cache import instance as player_cache

from mc_player_as_name import instance as as_names

from mojang.errors import NotFound
from minepi import Player
from io import BytesIO

load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

intent: Intents = discord.Intents.default()
client: Client = discord.Client(intents=intent)

tree = app_commands.CommandTree(client)

watch_command = WatchCommand("mc_watch", client)

tree.add_command(AddressCommand("mc_address"))
tree.add_command(watch_command)
tree.add_command(PlayerAsNameCommand("mc_player_as"))
tree.add_command(mc_server_status)
tree.add_command(mc_server_players)
tree.add_command(SkinCommand("mc_skin"))
tree.add_command(mc_reload)
tree.add_command(mc_save)
tree.add_command(mc_update_cache)
tree.add_command(mc_show_cache)


@client.event
async def on_ready():
    print(f"on ready at " + dt.datetime.now().strftime("[%Y/%m/%d] [%H:%M:%S]"))
    await tree.sync()
    if len(instance.address) > 0:
        mc_server_handler.instance.set_server(instance.address)
    if not say_from_console.is_running():
        await say_from_console.start()
    if not cache_update.is_running():
        await cache_update.start()
    if watch_command.watching and not watch_command.watch.is_running():
        await watch_command.watch.start()


JST = timezone(timedelta(hours=+9), "JST")

CACHE_UPDATE_TIMES = [
    time(0, 0, 0, tzinfo=JST),
]


@tasks.loop(time=CACHE_UPDATE_TIMES)
async def cache_update():
    print("Scheduled Cache update start at " + dt.datetime.now().strftime("[%Y/%m/%d] [%H:%M:%S]"))
    await player_cache.update()
    await as_names.update()
    print("Scheduled Cache updated at " + dt.datetime.now().strftime("[%Y/%m/%d] [%H:%M:%S]"))


@tasks.loop(seconds=1)
async def say_from_console():
    message: str = await ainput("msg >>> ")
    if message == "":
        print("error")
    elif message.startswith("/"):
        if message == "/reload":
            instance.load_from_jsonfile()
            if len(instance.address) > 0:
                mc_server_handler.instance.set_server(instance.address)
            print("reload finished.")
        elif message.startswith("/id "):
            try:
                splitted = message.split(" ")
                instance.say_channel_id = int(splitted[1])
                instance.save_to_jsonfile()
            except Exception as e:
                print("error\n" + str(e))
            else:
                print("success send channel id:" + splitted[1])
        elif message.startswith("/join "):
            try:
                splitted = message.split(" ")
                now = dt.datetime.now().strftime("[%H:%M:%S]")
                await client.get_channel(instance.say_channel_id).send(
                    f"入室通知 {now} : {splitted[1]}が参加しました。"
                )
            except Exception as e:
                print("error\n" + str(e))
        elif message.startswith("/leave "):
            try:
                splitted = message.split(" ")
                now = dt.datetime.now().strftime("[%H:%M:%S]")
                await client.get_channel(instance.say_channel_id).send(
                    f"退出通知 {now} : {splitted[1]}が退出しました。"
                )
            except Exception as e:
                print("error\n" + str(e))
        elif message.startswith("/skin "):
            try:
                splitted = message.split(" ")

                player = Player(name=splitted[1])
                await player.initialize()
                if player.skin is not None:
                    await player.skin.render_skin(hr=15, vr=345, ratio=30)
                    with BytesIO() as img_bin:
                        player.skin.skin.save(img_bin, "PNG")
                        img_bin.seek(0)
                        await client.get_channel(instance.say_channel_id).send(
                            f"{splitted[1]}さんのプレイヤーの全体像を生成しました。",
                            file=discord.File(fp=img_bin, filename="skin.png"))
                else:
                    print("error:player not found")
            except Exception as e:
                print("error\n" + str(e))
        elif message.startswith("/head "):
            try:
                splitted = message.split(" ")

                player = Player(name=splitted[1])
                await player.initialize()
                if player.skin is not None:
                    await player.skin.render_head(hr=15, vr=345, ratio=30)
                    with BytesIO() as img_bin:
                        player.skin.head.save(img_bin, "PNG")
                        img_bin.seek(0)
                        await client.get_channel(instance.say_channel_id).send(
                            f"{splitted[1]}さんのプレイヤーの頭を生成しました。",
                            file=discord.File(fp=img_bin, filename="head.png"))
                else:
                    print("error:player not found")
            except Exception as e:
                print("error\n" + str(e))
        else:
            print("error")
    else:
        now = dt.datetime.now().strftime("%H:%M:%S")
        await client.get_channel(instance.say_channel_id).send(str.strip(message).replace("%now", now))


client.run(DISCORD_TOKEN)
