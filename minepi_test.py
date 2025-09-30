
import asyncio
import minepi
from minepi import Player

async def main():
    p = Player(uuid="dbca8519088b4935a9bdc2145eccbba2")  # create a Player object by UUID
    await p.initialize()  # initialize the Player object

    await p.skin.render_skin(hr=15, vr=345, ratio=48)
    await p.skin.render_head(hr=15, vr=345, ratio=48)

    p.skin.skin.show()
    p.skin.head.show()

asyncio.run(main())