from mcstatus import JavaServer
from mcstatus.status_response import JavaStatusPlayer
from mcstatus.status_response import JavaStatusPlayers
from mcstatus.status_response import JavaStatusResponse

from typing import Optional


class MCServerHandler:

    def __init__(self):
        self.server: Optional[JavaServer] = None

    def has_server(self):
        return self.server is not None

    def set_server(self, address: str):
        self.server = JavaServer.lookup(address)

    def status(self) -> JavaStatusResponse:
        return self.server.status()

    def is_open_server(self) -> bool:
        try:
            self.status()
        except ConnectionRefusedError:
            return False
        else:
            return True

    def players(self) -> JavaStatusPlayers:
        return self.status().players

    def players_sample(self) -> Optional[list[JavaStatusPlayer]]:
        return self.players().sample


instance = MCServerHandler()
