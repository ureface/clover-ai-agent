import re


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


def is_blocked_list(command: str) -> bool:
    is_blocked = any(regex.search(command) for regex in BLOCKED_COMMANDS)
    return is_blocked
