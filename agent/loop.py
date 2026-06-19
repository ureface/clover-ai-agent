from llm.base import BaseLLM
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter
from agent.memory import Memory
from tools.registry import ToolRegistry


completer = WordCompleter(["/model", "/sessions", "/quit"], sentence=True)

def _startup(memory: Memory) -> None:
    sessions = memory.list_sessions()
    if not sessions:
        answer = input(
            "No one sessions is find. Would you like to create one? (y/n): "
        ).strip()

        if answer.lower() == "y":
            session_name = input("Enter a name for the session: ")
            memory.create_session(name=session_name, system_prompt=memory.system_prompt)
        else:
            print("Exiting...")
            raise SystemExit

    else:
        answer = input(
            "Resume the previous session? (y/n): "
        ).strip()

        if answer.lower() == "y":
            for i, session in enumerate(sessions, 1):
                print(f"({i}) {session['name']} | {session['preview'][:40]}")

            attempts = 0

            while attempts < 2:
                try:
                    choice = int(input("Choice: ")) - 1
                    memory.load_session(sessions[choice]["session_id"])

                    print("Session loaded.")
                    return

                except (ValueError, IndexError):
                    attempts += 1

                    if attempts < 2:
                        print("Invalid choice. Try one more time ...")

                    else:
                        print("Too many invalid choices. Exiting...")
                        raise SystemExit

        elif answer.lower() == "n":
            print("Creating a new session...")
            session_name = input("Enter a name for the session: ")
            memory.create_session(name=session_name, system_prompt=memory.system_prompt)

        else:
            print("Exiting ...")
            raise SystemExit

def _sessions_menu_list(memory: Memory):
    sessions = memory.list_sessions()
    if not sessions:
        print("No sessions found.")
        return

    answer = input(
        "You want to open(o) or delete(d) session? (o/d): "
    ).strip()

    if answer.lower() == "o":
        sessions = memory.list_sessions()
        print("List of you're sessions:")
        for index, session in enumerate(sessions, 1):
            print(f"{index}. {session['name']}")

        try:
            print(f"{len(sessions)} session(s) found.")
            pick_session = int(input("Enter the number of the session you want to switch to: ")) - 1

            if pick_session == len(sessions):
                return

            if pick_session < 0 or pick_session >= len(sessions):
                raise ValueError("Invalide picked session. Pleas enter a valid number.")
            if memory.session:
                memory.save_session()
            new_session = sessions[pick_session]
            if new_session["session_id"] == memory.session.get("session_id"):
                print("Cannot switch to the current session.")
                return
            memory.switch_session(new_session['session_id'])
            print(f"Switched to session: {new_session['name']}")

        except ValueError as e:
            print(f"invalid input: {e}")
        return

    elif answer.lower() == "d":
        sessions = memory.list_sessions()
        print("List of you're sessions, which one you want to delete:")
        for index, session in enumerate(sessions, 1):
            print(f"{index}. {session['name']}")

        try:
            print(f"{len(sessions)} session(s) found.")
            pick_session_to_delete = int(input("Enter the number of the session you want to delete: ")) - 1
            if pick_session_to_delete < 0 or pick_session_to_delete >= len(sessions):
                raise ValueError("Invalide picked session. Pleas enter a valid number.")

            confirm_delete_session = input("Are you sure you want to delete this session? (y/n): ")
            if confirm_delete_session.lower() == "y":
                delete = sessions[pick_session_to_delete]
                if delete["session_id"] == memory.session.get("session_id"):
                    print("Cannot delete the current session.")
                    return

                print(f"\033[2;37mDeleting session: \"{delete['name']}\"\033[0m")
                memory.delete_session(delete['session_id'])
                print(f"Session: \"{delete['name']}\" successfully deleted.")
            else:
                print("Session deletion cancelled.")
                return

        except ValueError as e:
            print(f"invalid input: {e}")
        return

def _planning(provider: BaseLLM, task: str) -> dict:
    messages = [
        {"role": "system", "content": "Break down the user's task into a clear step by step plan."},
        {"role": "user", "content": task}
    ]
    return provider.chat(messages)

def _is_complex_task(provider: BaseLLM, task: str) -> bool:
    complex_task_msg = [
        {"role": "system", "content": "Does this task require step-by-step planning? Answer only yes or no"},
        {"role": "user", "content": task}
    ]
    response = provider.chat(complex_task_msg)
    return "yes" in response["content"].lower()

def agent_loop(provider: BaseLLM, memory: Memory, registry: ToolRegistry):
    _startup(memory)
    while True:
        user_input = prompt("> ", completer = completer)
        if user_input.strip() == "":
            continue

        if user_input.lower() == "/quit":
            memory.save_session()
            break

        if user_input.lower().startswith("/session"):
            _sessions_menu_list(memory)
            continue

        if user_input.lower().startswith("/model"):
            models = provider.get_models()
            print("Available models:")
            for index, model in enumerate(models, 1):
                print(f"{index}. {model}")

            try:
                print(f"{len(models) + 1}. Exit")
                choice = int(input("Enter the number of the model you want to switch to: ")) - 1

                if choice == len(models):
                    continue
                if choice < 0 or choice >= len(models):
                    raise ValueError("Invalid choice. Please enter a valid number.")
                new_model = models[choice]
                provider._get_model(new_model)
                print(f"Switched to : {new_model}")
            except ValueError as e:
                print(f"Invalid input: {e}")
            continue

        try:
            memory.add_message("user", user_input)
            if len(user_input.split()) > 4 and not user_input.startswith("/"):
                if _is_complex_task(provider, user_input):
                    print("\033[2;37mPlanning...\033[0m")
                    _plan = _planning(provider, user_input)
                    memory.add_message("assistant", _plan["content"])

            tools = [t.params for t in registry.list()]
            response = provider.chat(memory.get_history(), tools=tools, stream=True)
            if response["type"] == "message":
                memory.add_message("assistant", response["content"])
            elif response["type"] == "tool_calls":
                tool = registry.get(response["tool"])
                result = tool.function(**response["arguments"])
                memory.add_message("tool", str(result), tool_name=tool.name)
                if result.get("returncode") == 1:
                    continue
                response = provider.chat(memory.get_history(), stream=True)
                memory.add_message("assistant", response["content"])

        except KeyboardInterrupt:
            print("\nInterrupted.")
            memory.clear_history()
            continue

        except ValueError as e:
            print(f"ValueError: {e}")
            continue

        except Exception as e:
            print(f"Error: {e}")
            continue
