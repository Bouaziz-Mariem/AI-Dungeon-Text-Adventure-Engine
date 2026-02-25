import random

from src.models.item import Item
from src.models.npc import NPC
from src.models.room import Room


# ---------------------------------------------------------------------------
# Content pools — raw data used for procedural generation
# ---------------------------------------------------------------------------

ROOM_TEMPLATES = [
    ("Dark Cave", "A damp cave with dripping walls and an echo that never ends."),
    ("Forest Clearing", "Sunlight filters through the canopy onto soft moss."),
    ("Abandoned Chapel", "Broken pews line the aisle. Dust motes drift in pale light."),
    ("River Bank", "A gentle river flows past smooth stones and tall reeds."),
    ("Crumbling Tower", "Spiral stairs wind upward through cracked stone walls."),
    ("Mushroom Grotto", "Enormous glowing mushrooms cast a blue-green haze."),
    ("Frozen Cavern", "Ice crystals coat every surface, refracting dim light."),
    ("Blacksmith's Ruin", "A collapsed forge still smells of soot and iron."),
    ("Witch's Hut", "Jars of strange things line the crooked shelves."),
    ("Throne Room", "A grand but decayed hall with a cracked marble throne."),
    ("Underground Lake", "Still black water stretches into unseen darkness."),
    ("Overgrown Courtyard", "Vines reclaim what was once a noble garden."),
]

ITEM_TEMPLATES = [
    ("Rusty Sword", "A worn but still sharp blade.", "weapon", {"damage": 8}, 15),
    ("Iron Shield", "Dented but sturdy.", "weapon", {"defense": 5}, 12),
    ("Health Potion", "A small red vial that restores health.", "potion", {"heal": 20}, 10),
    ("Mana Elixir", "A shimmering blue drink.", "potion", {"heal": 15}, 8),
    ("Skeleton Key", "An ancient key that might open something.", "key", {}, 25),
    ("Torch", "A wooden torch soaked in oil.", "misc", {}, 3),
    ("Gold Ring", "A simple gold band — could be valuable.", "misc", {}, 30),
    ("Leather Boots", "Worn boots that still have some life.", "misc", {}, 5),
    ("Healing Herb", "A fragrant green leaf with restorative properties.", "potion", {"heal": 10}, 4),
    ("Battle Axe", "A heavy axe with a chipped edge.", "weapon", {"damage": 12}, 20),
]

NPC_TEMPLATES = [
    {
        "name": "Old Wizard",
        "description": "A hunched figure in tattered robes, eyes glowing faintly.",
        "personality": "mysterious",
        "dialogue": {
            "neutral": ["Who goes there?", "State your business, traveler."],
            "friendly": ["Ah, welcome back friend!", "Need a spell cast?"],
            "hostile": ["You dare return?!", "Leave before I turn you to ash!"],
        },
        "health": 40,
        "attack_power": 8,
    },
    {
        "name": "Goblin Scout",
        "description": "A scrawny green creature clutching a crude spear.",
        "personality": "hostile",
        "dialogue": {
            "neutral": ["Grrr... what you want?", "No pass! Go away!"],
            "friendly": ["Okay okay, you friend now.", "Goblin share food maybe."],
            "hostile": ["KILL! KILL!", "You die now, human!"],
        },
        "state": "hostile",
        "health": 20,
        "attack_power": 6,
    },
    {
        "name": "Wandering Merchant",
        "description": "A cheerful trader with a heavy pack and a wide grin.",
        "personality": "friendly",
        "dialogue": {
            "neutral": ["Looking to trade?", "I've got wares if you've got coin."],
            "friendly": ["For you, a special price!", "Always good to see a friend."],
            "hostile": ["I don't deal with the likes of you.", "Stay away from my goods!"],
        },
        "state": "friendly",
        "health": 25,
        "attack_power": 3,
    },
    {
        "name": "Shadow Knight",
        "description": "A towering figure in black armor, silent and menacing.",
        "personality": "hostile",
        "dialogue": {
            "neutral": ["...", "You should not be here."],
            "friendly": ["Perhaps... you are worthy.", "I will let you pass."],
            "hostile": ["Draw your weapon.", "Your journey ends here."],
        },
        "state": "hostile",
        "health": 50,
        "attack_power": 12,
    },
    {
        "name": "Forest Sprite",
        "description": "A tiny glowing creature flitting between branches.",
        "personality": "friendly",
        "dialogue": {
            "neutral": ["Teehee! A visitor!", "Don't step on the flowers!"],
            "friendly": ["Follow me, I know a secret path!", "Want to see something shiny?"],
            "hostile": ["Bad human! Go away!", "The forest rejects you!"],
        },
        "state": "neutral",
        "health": 10,
        "attack_power": 2,
    },
]

DIRECTIONS = ["north", "south", "east", "west"]
OPPOSITES = {"north": "south", "south": "north", "east": "west", "west": "east"}


# ---------------------------------------------------------------------------
# Generator functions
# ---------------------------------------------------------------------------

def _create_items(count=2):
    """Pick random items from the pool."""
    templates = random.sample(ITEM_TEMPLATES, min(count, len(ITEM_TEMPLATES)))
    return [
        Item(name=t[0], description=t[1], item_type=t[2], effect=t[3], value=t[4])
        for t in templates
    ]


def _create_npc(template):
    """Create an NPC from a template dict."""
    return NPC(
        name=template["name"],
        description=template["description"],
        personality=template["personality"],
        dialogue=template["dialogue"],
        state=template.get("state", "neutral"),
        health=template.get("health", 30),
        attack_power=template.get("attack_power", 5),
    )


def generate_world(num_rooms=8):
    """
    Procedurally generate a connected world of rooms.

    Returns a dict of {room_id: Room} with items and NPCs scattered throughout.
    The first room_id is always "room_0" (the starting room).
    """
    num_rooms = min(num_rooms, len(ROOM_TEMPLATES))
    chosen_rooms = random.sample(ROOM_TEMPLATES, num_rooms)
    rooms = {}

    # 1. Create bare rooms
    for i, (name, desc) in enumerate(chosen_rooms):
        room_id = f"room_{i}"
        rooms[room_id] = Room(room_id=room_id, name=name, description=desc)

    room_ids = list(rooms.keys())

    # 2. Connect rooms into a guaranteed spanning path, then add extra edges
    #    Step A: shuffle and link sequentially so every room is reachable
    shuffled = room_ids[:]
    random.shuffle(shuffled)
    for idx in range(len(shuffled) - 1):
        _connect(rooms, shuffled[idx], shuffled[idx + 1])

    #    Step B: add a few random extra connections for variety
    extra = random.randint(1, max(1, num_rooms // 2))
    for _ in range(extra):
        a, b = random.sample(room_ids, 2)
        _connect(rooms, a, b)

    # 3. Scatter items — 1-2 items per room
    for room in rooms.values():
        room.items = _create_items(count=random.randint(1, 2))

    # 4. Place NPCs in ~40 % of rooms
    available_npcs = NPC_TEMPLATES[:]
    random.shuffle(available_npcs)
    npc_rooms = random.sample(room_ids, max(1, int(num_rooms * 0.4)))
    for i, rid in enumerate(npc_rooms):
        template = available_npcs[i % len(available_npcs)]
        rooms[rid].npcs.append(_create_npc(template))

    return rooms


def _connect(rooms, id_a, id_b):
    """Create a bidirectional exit between two rooms if a free direction exists."""
    room_a = rooms[id_a]
    room_b = rooms[id_b]

    # Find a direction not yet used in room_a whose opposite is free in room_b
    free_dirs = [
        d for d in DIRECTIONS
        if d not in room_a.exits and OPPOSITES[d] not in room_b.exits
    ]
    if not free_dirs:
        return  # no free direction pair available

    direction = random.choice(free_dirs)
    room_a.exits[direction] = id_b
    room_b.exits[OPPOSITES[direction]] = id_a
