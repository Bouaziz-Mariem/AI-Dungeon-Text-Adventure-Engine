import random


class NPC:
    """Represents a non-player character with a simple state machine."""

    VALID_STATES = ("neutral", "friendly", "hostile")

    def __init__(self, name, description, personality, dialogue, state="neutral",
                 health=30, max_health=30, attack_power=5):
        self.name = name
        self.description = description
        self.personality = personality  # "friendly", "hostile", "mysterious"
        self.dialogue = dialogue        # {"neutral": [...], "friendly": [...], "hostile": [...]}
        self.state = state
        self.health = health
        self.max_health = max_health
        self.attack_power = attack_power

    def __repr__(self):
        return f"NPC({self.name!r}, state={self.state!r})"

    def get_dialogue(self):
        """Return a random dialogue line based on current state."""
        lines = self.dialogue.get(self.state, ["..."])
        return random.choice(lines)

    def transition(self, new_state):
        """Transition the NPC to a new state."""
        if new_state in self.VALID_STATES:
            self.state = new_state

    def is_alive(self):
        return self.health > 0

    def to_dict(self):
        return {
            "name": self.name,
            "description": self.description,
            "personality": self.personality,
            "dialogue": self.dialogue,
            "state": self.state,
            "health": self.health,
            "max_health": self.max_health,
            "attack_power": self.attack_power,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            description=data["description"],
            personality=data["personality"],
            dialogue=data["dialogue"],
            state=data.get("state", "neutral"),
            health=data.get("health", 30),
            max_health=data.get("max_health", 30),
            attack_power=data.get("attack_power", 5),
        )
