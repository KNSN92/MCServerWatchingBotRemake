import aiohttp


async def aio_get_username(uuid):
    api_url = f"https://sessionserver.mojang.com/session/minecraft/profile/{uuid}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(api_url) as res:
                profile = await res.json()
                name = profile.get("name")
    except Exception:
        return None

    return name


async def aio_get_uuid(name):
    api_url = f"https://api.mojang.com/users/profiles/minecraft/{name}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(api_url) as res:
                profile = await res.json()
                uuid = profile.get("id")
    except Exception:
        return None

    return uuid
