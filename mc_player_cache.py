from mc_player_as_name import instance as as_names
from aiomojang import *

import os
import json
from typing import Optional


class McPlayerCache:

    def __init__(self):
        self.uuid2name_cache: dict[str, str] = {}
        self.load(DEFAULT_CACHE_FILE)

    async def get_name(self, uuid: str) -> Optional[str]:

        uuid = uuid.replace("-", "")

        if uuid in self.uuid2name_cache.keys():
            return self.uuid2name_cache[uuid]

        name = await aio_get_username(uuid)
        if name is None:
            return None

        self.uuid2name_cache[uuid] = name
        self.save(DEFAULT_CACHE_FILE)
        return name

    async def get_uuid(self, name: str) -> Optional[str]:
        if name in self.uuid2name_cache.values():
            return [k for k, v in self.uuid2name_cache.items() if v == name][0]

        uuid = await aio_get_uuid(name)
        if uuid is None:
            return None

        uuid = uuid.replace("-", "")

        self.uuid2name_cache[uuid] = name
        self.save(DEFAULT_CACHE_FILE)
        return uuid

    async def get_decorated_name(self, uuid: str) -> Optional[str]:
        if as_names.contain_as_name(uuid):
            return as_names.get_as_name(uuid)
        return await self.get_name(uuid) + "さん"

    async def update(self):
        new_uuid2name_cache = {}
        for k in self.uuid2name_cache.keys():
            res = await aio_get_username(k)
            if res is not None:
                new_uuid2name_cache[k] = res
        self.uuid2name_cache = new_uuid2name_cache
        self.save(DEFAULT_CACHE_FILE)

    def save(self, file: str):
        with open(file, "w") as f:
            json.dump(self.uuid2name_cache, f, indent=2, ensure_ascii=False)

    def load(self, file: str):
        if os.path.exists(file):
            with open(file, "r") as f:
                self.uuid2name_cache = json.load(f)


DEFAULT_CACHE_FILE = "player_cache.json"

instance: McPlayerCache = McPlayerCache()
