import json
import os


class Settings:

    def __init__(self, file: str):
        self.file = file
        self.address: str = ""
        self.say_channel_id: int = 0
        if os.path.isfile(file):
            self.load_from_jsonfile()
        else:
            self.save_to_jsonfile()

    def load_from_jsonfile(self):

        if not os.path.isfile(self.file):
            return

        with open(self.file, "r") as f:
            json_dict = json.load(f)
        self.address: str = json_dict["address"]
        self.say_channel_id: int = json_dict["say_channel_id"]

    def save_to_jsonfile(self):

        with open(self.file, "w") as f:
            json_dict: dict = {
                "address": self.address,
                "say_channel_id": self.say_channel_id,
            }
            json.dump(json_dict, f, indent=2, ensure_ascii=False)


DEFAULT_SETTING_FILE = "settings.json"

instance: Settings = Settings(DEFAULT_SETTING_FILE)
