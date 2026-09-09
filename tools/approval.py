import re
import json
from pathlib import Path

DEFAULT_ALLOWED_COMMANDS = ["ls", "pwd", "cat", "head", "tail", "find", "grep", "wc", "mkdir", "touch", "cp", "mv", "python3", "node", "npm", "echo", "env", "which", "whoami", "df", "du", "ps", "sed", "awk", "sort", "uniq", "cut"]

BLOCKED_COMMANDS = [
    re.compile(r"rm\s+-rf"),
    re.compile(r"\b(shutdown|reboot|halt|poweroff)\b"),
    re.compile(r"mkfs"),
    re.compile(r"fdisk"),
    re.compile(r"(wget|curl).*\|\s*(bash|sh)"),
    re.compile(r"chmod 777 /"),
    re.compile(r"chown.*-R.*/"),
    re.compile(r"> /dev/sda"),
    re.compile(r"fork bomb: :(){ :|:& };:"),
    re.compile(r"mv /* /dev/null"),
]

ALLOWED_COMMANDS = set(DEFAULT_ALLOWED_COMMANDS)
PAUSED_COMMANDS: set = set()
REMOVED_COMMANDS: set = set()

CONFIG_PATH = Path.home() / ".agentx" / "permissions.json"

def _load():
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text())
            return set(data.get("allowed", DEFAULT_ALLOWED_COMMANDS)), set(data.get("paused", [])), set(data.get("removed", []))
        except (json.JSONDecodeError, OSError):
            pass
    return set(DEFAULT_ALLOWED_COMMANDS), set(), set()

ALLOWED_COMMANDS, PAUSED_COMMANDS, REMOVED_COMMANDS = _load()

def _save():
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(
        {"allowed": sorted(ALLOWED_COMMANDS), "paused": sorted(PAUSED_COMMANDS), "removed": sorted(REMOVED_COMMANDS)},
        indent=2,
    ))
    return CONFIG_PATH

def is_allowed_list(command: str) -> bool:
    tokens = command.split()
    if not tokens:
        return False
    return tokens[0] in ALLOWED_COMMANDS and tokens[0] not in PAUSED_COMMANDS

def is_blocked_list(command: str) -> bool:
    is_blocked = any(regex.search(command) for regex in BLOCKED_COMMANDS)
    return is_blocked
