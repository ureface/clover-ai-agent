from tools.file_tool import read_file, create_file, edit_file


TRIGGER = "/file"
DESCRIPTION = "Add file into the contex of session"

def file_command(user_input: str):
    parts = user_input.split()

    if len(parts) < 2:
        return "Usage: /file <path>"

    path = parts[1]

    action = input("Action (edit): ").strip().lower()

    if action == "edit":
        return edit_file(path)

    return "Unknown action: " + action
