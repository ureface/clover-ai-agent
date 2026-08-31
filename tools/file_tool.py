from pathlib import Path
from tools.base import Tool


PROJECT_ROOT = Path.cwd().resolve()
MAX_FILE_SIZE = 200_000

def _resolved_safe_path(path: str) -> Path:
    resolved = (PROJECT_ROOT / path).resolve()

    if resolved != PROJECT_ROOT and PROJECT_ROOT not in resolved.parents:
        raise ValueError(f"Path '{path}' is outside the project root")

    return resolved

def create_file(path: str, content: str = ""):
    resolved = _resolved_safe_path(path)

    if resolved.exists():
        return {"stdout": "", "stderr": f"'{path}' already exists", "returncode": 1}

    answer = input(f"Create file '{path}'? (y/n): ").strip().lower()

    if answer != "y":
        return {"stdout": "", "stderr": "File creation rejected by user.", "returncode": 1}

    resolved.parent.mkdir(parents=True, exist_ok=True)

    with open(resolved, "w") as f:
        f.write(content)

    return {"stdout": f"File '{path}' created.", "stderr": "", "returncode": 0}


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


def edit_file(path: str, new_content: str = ""):
    resolved = _resolved_safe_path(path)

    if not resolved.exists():
        return {"stdout": "", "stderr": f"File '{path}' does not exist", "returncode": 1}

    if not resolved.is_file():
        return {"stdout": "", "stderr": f"'{path}' is not a file", "returncode": 1}

    current_content = resolved.read_text()

    print(f"Current content of '{path}':")
    print(current_content)

    if new_content == "":
        new_content = input(f"Write the new content for '{path}': ")

    if len(new_content.encode("utf-8")) > MAX_FILE_SIZE:
        return {"stdout": "", "stderr": f"'{path}' exceeds max size of {MAX_FILE_SIZE} bytes", "returncode": 1}

    print("\nNew content:")
    print(new_content)

    answer = input(
        f"Confirm changes for this file '{path}'? (y/n): "
    ).strip().lower()

    if answer != "y":
        return {
            "stdout": "",
            "stderr": "File edit rejected by user.",
            "returncode": 1
        }

    try:
        with open(resolved, "w") as f:
            f.write(new_content)
    except ValueError as e:
        return {
            "stdout": "",
            "stderr": str(e),
            "returncode": 1
        }

    return {
        "stdout": f"File '{path}' edited.",
        "stderr": "",
        "returncode": 0
    }

def delete_file(path: str):
    resolved = _resolved_safe_path(path)

    if not resolved.exists():
        return {"stdout": "", "stderr": f"File '{path}' does not exist", "returncode": 1}

    if not resolved.is_file():
       return {"stdout": "", "stderr": f"'{path}' is not a file", "returncode": 1}

    answer = input(f"Are you sure you want to delete '{path}'? (y/n): ")

    if answer.lower() != "y":
        return {"stdout": "", "stderr": "File deletion cancelled.", "returncode": 1}

    try:
        resolved.unlink()
    except OSError as e:
        return {"stdout": "", "stderr": str(e), "returncode": 1}

    return {"stdout": f"File '{path}' deleted.", "stderr": "", "returncode": 0}

CREATE_FILE_TOOL = Tool(
    name="create_file",
    function=create_file,
    description="Create a new file with the given content. Fails if the file already exists.",
    params={
        "type":"function",
        "function":{
            "name":"create_file",
            "description":"Create a new file with the given content. Fails if the file already exists.",
            "parameters":{
                "type":"object",
                "properties":{
                    "path":{
                        "type":"string"
                    },
                    "content":{
                        "type":"string"
                    }
                },
                "required":["path", "content"]
            }
        }
    }
)

READ_FILE_TOOL = Tool(
    name="read_file",
    function=read_file,
    description="Read the contents of a text file.",
    params={
        "type":"function",
        "function":{
            "name":"read_file",
            "description":"Read the contents of a text file.",
            "parameters":{
                "type":"object",
                "properties":{
                    "path":{
                        "type":"string"
                    }
                },
                "required":["path"]
            }
        }
    }
)


EDIT_FILE_TOOL = Tool(
    name="edit_file",
    function=edit_file,
    description="Can edit current opened file.",
    params={
        "type":"function",
        "function":{
            "name":"edit_file",
            "description":"Can edit opened file.",
            "parameters":{
                "type":"object",
                "properties":{
                    "path":{
                        "type":"string"
                    },
                    "new_content":{
                        "type":"string"
                    }
                },
                "required": ["path", "new_content"]
            }
        }
    }
)


DELETE_FILE_TOOL = Tool(
    name="delete_file",
    function=delete_file,
    description="Delete a file.",
    params={
        "type":"function",
        "function":{
            "name":"delete_file",
            "description":"Delete a file.",
            "parameters":{
                "type":"object",
                "properties":{
                    "path":{
                        "type":"string"
                    }
                },
                "required":["path"]
            }
        }
    }
)
