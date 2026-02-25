import random

from src.ui.display import display_combat_hit, display_combat_miss, display_message
from colorama import Fore


def combat_round(player, npc):
    """
    Execute one round of combat between the player and an NPC.

    Returns:
        "victory"  — NPC is dead
        "defeat"   — Player is dead
        "ongoing"  — Both still alive
    """
    # --- Player attacks ---
    roll = random.randint(1, 20)
    if roll > 4:  # 80% hit chance
        damage = random.randint(1, player.attack_power)
        npc.health = max(npc.health - damage, 0)
        display_combat_hit("You", npc.name, damage)
        display_message(f"  {npc.name} health: {npc.health}/{npc.max_health}", Fore.YELLOW)
    else:
        display_combat_miss("You")

    # --- Check if NPC is dead ---
    if not npc.is_alive():
        display_message(f"\nYou defeated {npc.name}!", Fore.GREEN)
        return "victory"

    # --- NPC retaliates ---
    npc_roll = random.randint(1, 20)
    if npc_roll > 6:  # 70% hit chance
        npc_damage = random.randint(1, npc.attack_power)
        player.take_damage(npc_damage)
        display_combat_hit(npc.name, "you", npc_damage)
        display_message(f"  Your health: {player.health}/{player.max_health}", Fore.YELLOW)
    else:
        display_combat_miss(npc.name)

    # --- Check if player is dead ---
    if not player.is_alive():
        display_message("\nYou have fallen...", Fore.RED)
        return "defeat"

    return "ongoing"
