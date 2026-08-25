from pathlib import Path
from tools.base import Tool


PROJECT_ROOT = Path.cwd().resolve()
MAX_FILE_SIZE = 200_000

def _resolved_safe_path(path: str) -> Path:
    resolved = (PROJECT_ROOT / path).resolve()

    if resolved != PROJECT_ROOT and PROJECT_ROOT not in resolved.parents:
        raise ValueError(f"Path '{path}' is outside the project root")

    return resolved

def read_file(path: str):
    resolved = _resolved_safe_path(path)

    if not resolved.exists():
        return {"stdout": "", "stderr": f"File '{path}' does not exist", "returncode": 1}

    if not resolved.is_file():
        return {"stdout": "", "stderr": f"'{path}' is not a file", "returncode": 1}

    if resolved.stat().st_size > MAX_FILE_SIZE:
        return {"stdout": "", "stderr": f"'{path}' exceeds max size of {MAX_FILE_SIZE} bytes", "returncode": 1}

    try:
        content = resolved.read_text()
    except UnicodeDecodeError:
        return {"stdout": "", "stderr": f"'{path}' is not a valid text (binary?)", "returncode": 1}

    return {"stdout": content, "stderr": "", "returncode": 0}
