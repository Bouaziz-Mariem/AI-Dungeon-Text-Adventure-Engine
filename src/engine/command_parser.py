import re

import nltk
from nltk.stem import WordNetLemmatizer

# ---------------------------------------------------------------------------
# Intent vocabulary — maps canonical intent to recognized verbs
# ---------------------------------------------------------------------------

INTENTS = {
    "move":      ["go", "walk", "move", "head", "travel", "run", "enter"],
    "take":      ["take", "pick", "grab", "get", "collect", "loot"],
    "drop":      ["drop", "leave", "discard", "throw"],
    "look":      ["look", "examine", "inspect", "describe", "search"],
    "talk":      ["talk", "speak", "ask", "greet", "chat", "say"],
    "attack":    ["attack", "fight", "hit", "strike", "slash", "kill", "punch"],
    "use":       ["use", "drink", "eat", "apply", "consume", "open"],
    "inventory": ["inventory", "items", "bag", "backpack", "i"],
    "help":      ["help", "commands"],
    "save":      ["save"],
    "load":      ["load", "restore"],
    "quit":      ["quit", "exit", "bye", "q"],
}

# Reverse lookup: verb → intent
_VERB_TO_INTENT = {}
for intent, verbs in INTENTS.items():
    for verb in verbs:
        _VERB_TO_INTENT[verb] = intent

# Words to strip from input before extracting the target
STOP_WORDS = {"the", "a", "an", "to", "at", "up", "on", "in", "with", "my", "around"}

# Direction aliases so "go n" works as well as "go north"
DIRECTION_ALIASES = {
    "n": "north", "s": "south", "e": "east", "w": "west",
    "north": "north", "south": "south", "east": "east", "west": "west",
}

_lemmatizer = WordNetLemmatizer()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_command(raw_input):
    """
    Parse free-text player input into (intent, target).

    Returns:
        (str, str) — e.g. ("move", "north"), ("take", "rusty sword"),
                      or ("unknown", <original input>) if unrecognized.
    """
    text = raw_input.strip().lower()
    if not text:
        return ("unknown", "")

    # Tokenize
    tokens = nltk.word_tokenize(text)

    # Lemmatize verbs so "attacks" → "attack", "drinking" → "drink"
    lemmatized = [_lemmatizer.lemmatize(t, pos="v") for t in tokens]

    # --- Try to match the first recognized verb ---
    intent = None
    verb_index = None
    for i, token in enumerate(lemmatized):
        if token in _VERB_TO_INTENT:
            intent = _VERB_TO_INTENT[token]
            verb_index = i
            break

    # --- Bare direction shortcut: "north", "n", "south" etc. ---
    if intent is None and len(tokens) == 1 and tokens[0] in DIRECTION_ALIASES:
        return ("move", DIRECTION_ALIASES[tokens[0]])

    if intent is None:
        return ("unknown", text)

    # --- No-target intents ---
    if intent in ("inventory", "help", "save", "load", "quit"):
        return (intent, "")

    # "look" with no target is valid (look around the room)
    if intent == "look" and verb_index == len(tokens) - 1:
        return ("look", "")

    # --- Extract target: everything after the verb, minus stop words ---
    target_tokens = [
        t for t in tokens[verb_index + 1:]
        if t not in STOP_WORDS
    ]
    target = " ".join(target_tokens)

    # Resolve direction aliases for move commands
    if intent == "move" and target in DIRECTION_ALIASES:
        target = DIRECTION_ALIASES[target]

    return (intent, target)
