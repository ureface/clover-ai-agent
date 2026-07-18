import subprocess
from tools.base import Tool
from .approval import is_blocked_list


def is_allowed_list(command: str) -> bool:
    is_allowed = [
        "ls", "pwd", "cat", "head", "tail", "find", "grep", "wc", "mkdir", "touch", "cp", "mv", "python3", "node", "npm", "echo", "env", "which", "whoami", "df", "du", "ps", "sed", "awk", "sort", "uniq", "cut"
    ]
    return command.split()[0] in is_allowed

def run_shell(command: str):
    if is_blocked_list(command):
        raise ValueError("Command blocked")

    if not is_allowed_list(command):
        raise ValueError("Command not allowed")

    answer = input(f"Run command: '{command}'? (y/n): ").strip().lower()

    if answer.lower() != "y":
        return {"stdout": "", "stderr": "Command rejected by user.", "returncode": 1}

    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True
    )

    return {"stdout": result.stdout, "stderr": result.stderr, "returncode": result.returncode}


SHELL_TOOL = Tool(
    name="shell",
    function=run_shell,
    description="Run shell commands on the local machine and returns the output.",
    params={
        "type": "function",
        "function": {
            "name": "shell",
            "description": "Run shell commands on the local machine and returns the output.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"}
                },
                "required": ["command"]
            }
        }
    }
)
