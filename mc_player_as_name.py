from settings import instance as setting
from aiomojang import *

import os
import json
from typing import Optional


class McPlayerAsName:

    def __init__(self):
        self.uuid2as_name: dict[str, dict[str, str]] = {}
        self.load()

    async def add_as_name(self, uuid: str, as_name: str):
        self.uuid2as_name[uuid] = {}
        self.uuid2as_name[uuid]["name"] = await aio_get_username(uuid)
        self.uuid2as_name[uuid]["as"] = as_name

    def modify_as_name(self, uuid: str, as_name):
        self.uuid2as_name[uuid]["as"] = as_name

    def remove_as_name(self, uuid: str):
        del self.uuid2as_name[uuid]

    def contain_as_name(self, uuid: str):
        return uuid in self.uuid2as_name.keys()

    def get_as_name_length(self):
        return len(self.uuid2as_name)

    def get_as_name(self, uuid: str) -> Optional[str]:
        v = self.uuid2as_name.get(uuid)
        if v is not None:
            return v.get("as")
        return None

    def get_name_to_as_name_dict(self):
        return {v["name"]: v["as"] for v in self.uuid2as_name.values()}

    async def update(self):
        for k, v in self.uuid2as_name.items():
            n = v["name"]
            res = await aio_get_username(n)
            if res is not None:
                self.uuid2as_name[k]["name"] = res
        self.save()

    def save(self):
        with open(DEFAULT_CACHE_FILE, "w") as f:
            json.dump(self.uuid2as_name, f, indent=2, ensure_ascii=False)

    def load(self):
        if os.path.exists(DEFAULT_CACHE_FILE):
            with open(DEFAULT_CACHE_FILE, "r") as f:
                self.uuid2as_name = json.load(f)


DEFAULT_CACHE_FILE = "player_as_name.json"

instance: McPlayerAsName = McPlayerAsName()
