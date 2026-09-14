from tools.shell import SHELL_TOOL
import re, json, shlex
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

SHELL_SPLIT_RE = re.compile(r"&&|\|\||[;&|]")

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

def _split_commands(commands: str) -> list[str]:
    return [part.strip() for part in SHELL_SPLIT_RE.split(commands) if part.strip()]

def is_allowed_list(command: str) -> bool:
    sub_commands = _split_commands(command)
    if not sub_commands:
        return False

    for sub in sub_commands:
        try:
            tokens = shlex.split(sub)
        except ValueError:
            return False

        if not tokens:
            return False

        head = tokens[0]
        if head not in ALLOWED_COMMANDS or head in PAUSED_COMMANDS:
            return False

    return True

def is_blocked_list(command: str) -> bool:
    if any(regex.search(command) for regex in BLOCKED_COMMANDS):
        return True

    sub_commands = _split_commands(command)
    for sub in sub_commands:
        try:
            tokens = shlex.split(sub)
        except ValueError:
            return True

        if tokens and tokens[0] in REMOVED_COMMANDS:
            return True

    return False






# def is_blocked_list(command: str) -> bool:
#     is_blocked = any(regex.search(command) for regex in BLOCKED_COMMANDS)
#     return is_blocked
