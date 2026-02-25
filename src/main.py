import random

from colorama import Fore, Style

from src.engine.command_parser import parse_command
from src.engine.combat import combat_round
from src.engine.game_state import save_game, load_game
from src.engine.world_generator import generate_world
from src.models.player import Player
from src.ui.display import (
    display_room,
    display_inventory,
    display_help,
    display_message,
)


# ---------------------------------------------------------------------------
# Handler functions — one per intent
# ---------------------------------------------------------------------------

def handle_move(player, world, direction):
    room = world[player.current_room_id]
    if direction in room.exits:
        player.current_room_id = room.exits[direction]
        display_room(player, world)
    elif not direction:
        display_message("Go where? Try: go north, go south, go east, go west", Fore.YELLOW)
    else:
        display_message(f"You can't go {direction}.", Fore.YELLOW)


def handle_take(player, world, target):
    if not target:
        display_message("Take what?", Fore.YELLOW)
        return
    room = world[player.current_room_id]
    for i, item in enumerate(room.items):
        if target in item.name.lower():
            player.add_item(room.items.pop(i))
            display_message(f"You picked up the {item.name}.", Fore.GREEN)
            return
    display_message(f"There's no '{target}' here to take.", Fore.YELLOW)


def handle_drop(player, world, target):
    if not target:
        display_message("Drop what?", Fore.YELLOW)
        return
    item = player.remove_item(target)
    if item:
        room = world[player.current_room_id]
        room.items.append(item)
        display_message(f"You dropped the {item.name}.", Fore.GREEN)
    else:
        display_message(f"You don't have '{target}'.", Fore.YELLOW)


def handle_look(player, world, target):
    if not target:
        display_room(player, world)
        return
    # Try to examine an item in inventory
    item = player.find_item(target)
    if item:
        display_message(f"{item.name}: {item.description}", Fore.GREEN)
        if item.effect:
            display_message(f"  Effect: {item.effect}", Fore.CYAN)
        return
    # Try to examine an item on the floor
    room = world[player.current_room_id]
    for item in room.items:
        if target in item.name.lower():
            display_message(f"{item.name}: {item.description}", Fore.GREEN)
            if item.effect:
                display_message(f"  Effect: {item.effect}", Fore.CYAN)
            return
    # Try to examine an NPC
    npc = _find_npc(world, player, target)
    if npc:
        display_message(f"{npc.name}: {npc.description}", Fore.MAGENTA)
        display_message(f"  State: {npc.state}  |  Health: {npc.health}/{npc.max_health}", Fore.YELLOW)
        return
    display_message(f"You don't see '{target}' here.", Fore.YELLOW)


def handle_talk(player, world, target):
    if not target:
        display_message("Talk to whom?", Fore.YELLOW)
        return
    npc = _find_npc(world, player, target)
    if npc:
        line = npc.get_dialogue()
        display_message(f'{npc.name}: "{line}"', Fore.MAGENTA)
    else:
        display_message(f"There's no one called '{target}' here.", Fore.YELLOW)


def handle_attack(player, world, target):
    if not target:
        display_message("Attack what?", Fore.YELLOW)
        return
    npc = _find_npc(world, player, target)
    if not npc:
        display_message(f"There's no '{target}' here to fight.", Fore.YELLOW)
        return
    if not npc.is_alive():
        display_message(f"{npc.name} is already dead.", Fore.YELLOW)
        return

    # Attacking makes the NPC hostile
    npc.transition("hostile")
    display_message(f"\n--- Combat with {npc.name}! ---", Fore.RED)

    result = combat_round(player, npc)

    if result == "victory":
        # Remove dead NPC from room, drop a random reward
        room = world[player.current_room_id]
        room.npcs.remove(npc)
    elif result == "defeat":
        display_message("\n=== GAME OVER ===", Fore.RED)
        display_message("You have been slain. Your adventure ends here.", Fore.RED)
        raise SystemExit


def handle_use(player, world, target):
    if not target:
        display_message("Use what?", Fore.YELLOW)
        return
    item = player.find_item(target)
    if not item:
        display_message(f"You don't have '{target}'.", Fore.YELLOW)
        return

    used = False
    if "heal" in item.effect:
        amount = item.effect["heal"]
        player.heal(amount)
        display_message(f"You use the {item.name}. Health restored by {amount}.", Fore.GREEN)
        display_message(f"  Health: {player.health}/{player.max_health}", Fore.YELLOW)
        used = True

    if used:
        player.remove_item(item.name)
    else:
        display_message(f"You're not sure how to use the {item.name}.", Fore.YELLOW)


def handle_save(player, world):
    save_game(player, world)


def handle_load(player, world):
    result = load_game()
    if result:
        return result
    return player, world


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _find_npc(world, player, target):
    """Find an NPC in the current room by partial name match."""
    room = world[player.current_room_id]
    for npc in room.npcs:
        if target in npc.name.lower():
            return npc
    return None


# ---------------------------------------------------------------------------
# Game setup & main loop
# ---------------------------------------------------------------------------

def start_game():
    """Initialize and run the game."""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}")
    print("=" * 50)
    print("   AI DUNGEON TEXT ADVENTURE ENGINE")
    print("=" * 50)
    print(f"{Style.RESET_ALL}")
    print(f"{Fore.WHITE}A world of danger and mystery awaits...")
    print(f"Type {Fore.GREEN}help{Fore.WHITE} for a list of commands.\n")

    # Generate world
    world = generate_world(num_rooms=8)
    player = Player(name="Adventurer")
    player.current_room_id = "room_0"

    # Show starting room
    display_room(player, world)

    # Main loop
    while True:
        try:
            raw = input(f"\n{Fore.WHITE}> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            display_message("Goodbye, adventurer!", Fore.CYAN)
            break

        if not raw:
            continue

        intent, target = parse_command(raw)

        if intent == "quit":
            display_message("Goodbye, adventurer!", Fore.CYAN)
            break
        elif intent == "look":
            handle_look(player, world, target)
        elif intent == "move":
            handle_move(player, world, target)
        elif intent == "take":
            handle_take(player, world, target)
        elif intent == "drop":
            handle_drop(player, world, target)
        elif intent == "inventory":
            display_inventory(player)
        elif intent == "talk":
            handle_talk(player, world, target)
        elif intent == "attack":
            handle_attack(player, world, target)
        elif intent == "use":
            handle_use(player, world, target)
        elif intent == "save":
            handle_save(player, world)
        elif intent == "load":
            player, world = handle_load(player, world)
            display_room(player, world)
        elif intent == "help":
            display_help()
        else:
            display_message("I don't understand that command. Type 'help' for options.", Fore.YELLOW)


if __name__ == "__main__":
    start_game()
