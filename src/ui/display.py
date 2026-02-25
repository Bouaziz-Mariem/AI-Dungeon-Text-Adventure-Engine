from colorama import Fore, Style, init

init(autoreset=True)


def display_room(player, world):
    """Print the current room's full description."""
    room = world[player.current_room_id]
    print(f"\n{Fore.CYAN}{Style.BRIGHT}=== {room.name} ==={Style.RESET_ALL}")
    print(f"{Fore.WHITE}{room.description}")
    print(f"{Fore.YELLOW}Exits: {', '.join(room.exits.keys())}")
    if room.items:
        names = ", ".join(item.name for item in room.items)
        print(f"{Fore.GREEN}Items here: {names}")
    if room.npcs:
        for npc in room.npcs:
            status = f" [hostile]" if npc.state == "hostile" else ""
            print(f"{Fore.MAGENTA}{npc.name}{status} — {npc.description}")
    print(f"{Fore.RED}Health: {player.health}/{player.max_health}")


def display_inventory(player):
    """Print the player's inventory."""
    if not player.inventory:
        print(f"{Fore.YELLOW}Your bag is empty.")
        return
    print(f"\n{Fore.CYAN}{Style.BRIGHT}=== Inventory ==={Style.RESET_ALL}")
    for item in player.inventory:
        print(f"  {Fore.GREEN}{item.name}{Fore.WHITE} — {item.description}")


def display_help():
    """Print available commands."""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}=== Commands ==={Style.RESET_ALL}")
    commands = [
        ("go <direction>", "Move north, south, east, or west (or just n/s/e/w)"),
        ("look", "Examine the current room"),
        ("examine <target>", "Look closely at an item or NPC"),
        ("take <item>", "Pick up an item"),
        ("drop <item>", "Drop an item from your inventory"),
        ("use <item>", "Use an item (drink potion, etc.)"),
        ("talk <npc>", "Talk to an NPC"),
        ("attack <npc>", "Attack an NPC"),
        ("inventory", "Show your inventory (or just 'i')"),
        ("save", "Save your game"),
        ("load", "Load a saved game"),
        ("help", "Show this help message"),
        ("quit", "Exit the game"),
    ]
    for cmd, desc in commands:
        print(f"  {Fore.GREEN}{cmd:<20}{Fore.WHITE}{desc}")


def display_combat_hit(attacker_name, target_name, damage):
    print(f"{Fore.RED}{attacker_name} hits {target_name} for {damage} damage!")


def display_combat_miss(attacker_name):
    print(f"{Fore.YELLOW}{attacker_name} missed!")


def display_message(text, color=Fore.WHITE):
    print(f"{color}{text}")
