from src.models.item import Item
from src.models.npc import NPC


class Room:
    """Represents a room (node) in the world graph."""

    def __init__(self, room_id, name, description, exits=None, items=None, npcs=None):
        self.room_id = room_id
        self.name = name
        self.description = description
        self.exits = exits or {}      # {"north": room_id, "south": room_id}
        self.items = items or []      # list of Item objects
        self.npcs = npcs or []        # list of NPC objects

    def __repr__(self):
        return f"Room({self.room_id!r}, {self.name!r})"

    def to_dict(self):
        return {
            "room_id": self.room_id,
            "name": self.name,
            "description": self.description,
            "exits": self.exits,
            "items": [item.to_dict() for item in self.items],
            "npcs": [npc.to_dict() for npc in self.npcs],
        }

    @classmethod
    def from_dict(cls, data):
        items = [Item.from_dict(i) for i in data.get("items", [])]
        npcs = [NPC.from_dict(n) for n in data.get("npcs", [])]
        return cls(
            room_id=data["room_id"],
            name=data["name"],
            description=data["description"],
            exits=data.get("exits", {}),
            items=items,
            npcs=npcs,
        )
