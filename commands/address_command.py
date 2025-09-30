from discord import Intents, Client, Interaction, app_commands

import mc_server_handler
from settings import instance


class AddressCommand(app_commands.Group):

    def __init__(self, name: str):
        super().__init__(name=name)

    @app_commands.command(name="set", description="監視するサーバーアドレスを設定します。")
    async def set(self, ctx: Interaction, address: str):
        instance.address = address
        mc_server_handler.instance.set_server(address)
        instance.save_to_jsonfile()
        await ctx.response.send_message(f"監視するサーバーアドレスを{address}に設定しました。")

    @app_commands.command(name="get", description="現在監視しているサーバーのアドレスを表示します。")
    async def get(self, ctx: Interaction):
        address = instance.address
        if len(address) == 0:
            await ctx.response.send_message(
                "サーバーアドレスが設定されてないようです。サーバーアドレスを設定して下さい。")
            return
        await ctx.response.send_message(f"現在監視しているサーバーのアドレスは{address}です。")
