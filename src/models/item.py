class Item:
    """Represents an item in the game world."""

    def __init__(self, name, description, item_type="misc", effect=None, value=0):
        self.name = name
        self.description = description
        self.item_type = item_type    # "weapon", "potion", "key", "misc"
        self.effect = effect or {}    # e.g. {"heal": 10} or {"damage": 5}
        self.value = value

    def __repr__(self):
        return f"Item({self.name!r}, type={self.item_type!r})"

    def to_dict(self):
        return {
            "name": self.name,
            "description": self.description,
            "item_type": self.item_type,
            "effect": self.effect,
            "value": self.value,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            description=data["description"],
            item_type=data.get("item_type", "misc"),
            effect=data.get("effect", {}),
            value=data.get("value", 0),
        )
