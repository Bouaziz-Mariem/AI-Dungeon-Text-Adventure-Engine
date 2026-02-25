import json
import os

from src.models.player import Player
from src.models.room import Room
from colorama import Fore
from src.ui.display import display_message

SAVE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "saves")
DEFAULT_SAVE = os.path.join(SAVE_DIR, "savegame.json")


def save_game(player, world, filepath=None):
    """Serialize the full game state to a JSON file."""
    filepath = filepath or DEFAULT_SAVE
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    state = {
        "player": player.to_dict(),
        "world": {rid: room.to_dict() for rid, room in world.items()},
    }
    with open(filepath, "w") as f:
        json.dump(state, f, indent=2)

    display_message("Game saved.", Fore.GREEN)


def load_game(filepath=None):
    """Deserialize game state from a JSON file. Returns (player, world) or None on failure."""
    filepath = filepath or DEFAULT_SAVE

    if not os.path.exists(filepath):
        display_message("No save file found.", Fore.RED)
        return None

    with open(filepath, "r") as f:
        state = json.load(f)

    player = Player.from_dict(state["player"])
    world = {rid: Room.from_dict(data) for rid, data in state["world"].items()}

    display_message("Game loaded.", Fore.GREEN)
    return player, world
