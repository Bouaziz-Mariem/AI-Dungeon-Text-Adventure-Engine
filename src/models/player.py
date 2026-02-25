from src.models.item import Item


class Player:
    """Represents the player character."""

    def __init__(self, name="Adventurer", health=100, max_health=100,
                 attack_power=10, inventory=None, current_room_id=None):
        self.name = name
        self.health = health
        self.max_health = max_health
        self.attack_power = attack_power
        self.inventory = inventory or []    # list of Item objects
        self.current_room_id = current_room_id

    def __repr__(self):
        return f"Player({self.name!r}, health={self.health}/{self.max_health})"

    def add_item(self, item):
        """Add an item to inventory."""
        self.inventory.append(item)

    def remove_item(self, item_name):
        """Remove an item from inventory by name. Returns the item or None."""
        for i, item in enumerate(self.inventory):
            if item.name.lower() == item_name.lower():
                return self.inventory.pop(i)
        return None

    def find_item(self, item_name):
        """Find an item in inventory by name (partial match). Returns the item or None."""
        for item in self.inventory:
            if item_name.lower() in item.name.lower():
                return item
        return None

    def heal(self, amount):
        """Heal the player, clamped to max_health."""
        self.health = min(self.health + amount, self.max_health)

    def take_damage(self, amount):
        """Apply damage to the player, floored at 0."""
        self.health = max(self.health - amount, 0)

    def is_alive(self):
        return self.health > 0

    def to_dict(self):
        return {
            "name": self.name,
            "health": self.health,
            "max_health": self.max_health,
            "attack_power": self.attack_power,
            "inventory": [item.to_dict() for item in self.inventory],
            "current_room_id": self.current_room_id,
        }

    @classmethod
    def from_dict(cls, data):
        inventory = [Item.from_dict(i) for i in data.get("inventory", [])]
        return cls(
            name=data["name"],
            health=data["health"],
            max_health=data["max_health"],
            attack_power=data["attack_power"],
            inventory=inventory,
            current_room_id=data.get("current_room_id"),
        )
