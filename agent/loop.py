from llm.base import BaseLLM
from typing import cast
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter
from agent.memory import Memory
from tools.registry import ToolRegistry
from llm.ollama_provider import OllamaProvider
from agent import distillation
from commands import session
from commands import title
from commands import status
from commands import distill
from commands import compress
from commands import history
from commands import export
from commands import file
from commands import files_tree
from commands import list_tools
from commands import retry
from commands import clear
from commands import save
from commands import model
from commands import quit
from commands import help
from commands import prompt_system
from commands import prompt_session
from commands import permissions
from commands import provider as provider_cmd
from commands.base import CommandContext


completer = WordCompleter(["/provider", "/model", "/session", "/distill", "/prompt-system", "/prompt-session", "/files-tree", "/file", "/tools", "/export", "/permissions", "/status", "/title", "/retry", "/history", "/save", "/clear", "/help", "/quit"], sentence=True)
MAX_STEPS = 6

def _startup(ctx: CommandContext) -> None:
    memory = ctx.memory
    provider = ctx.provider
    model = provider.model
    models = provider.get_models()
    sessions = memory.list_sessions()

    if not sessions:
        answer = input("No one sessions is find. Would you like to create one? (y/n): ").strip()

        if answer.lower() == "y":
            session_name = input("Enter a name for the session: ")
            memory.create_session(name=session_name, system_prompt=memory.system_prompt, model=model)
        else:
            print("Exiting...")
            raise SystemExit

    else:
        answer = input("Resume the previous session? (y/n): ").strip()

        if answer.lower() == "y":
            for i, session in enumerate(sessions, 1):
                print(f"({i}) {session['name']} | {session['preview'][:40]}")

            attempts = 0
            while attempts < 2:
                try:
                    choice = int(input("Choice: ")) - 1
                    memory.load_session(sessions[choice]["session_id"])
                    saved_model = cast(str, memory.session.get("model", ""))
                    if saved_model in models:
                        provider._get_model(saved_model)
                    else:
                        print(f"\033[2;37mSaved model '{saved_model}' is not available, using {provider.model}.\033[0m")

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

            print("Pick model to start a session:")

            for index, model in enumerate(models, 1):
                print(f"{index}. {model}")
            try:
                choice_start_model = int(input("Enter the number of the model you want to switch to: ")) - 1
            except ValueError:
                print("Invalid choice. Exiting...")
                raise SystemExit

            if choice_start_model < 0 or choice_start_model >= len(models):
                print("Invalid choice. Exiting...")
                raise SystemExit

            start_model = models[choice_start_model]
            provider._get_model(start_model)

            if provider.supports_tools():
                print(f"\033[2;37m{start_model} supports tools, they will be enabled.\033[0m")
            else:
                print(f"\033[2;37m{start_model} doesn't support tools, they will be disabled.\033[0m")

            memory.create_session(name=session_name, system_prompt=memory.system_prompt, model=start_model)

        else:
            print("Exiting ...")
            raise SystemExit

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


def agent_loop(ctx: CommandContext, provider: BaseLLM, memory: Memory, registry: ToolRegistry):
    _startup(ctx)
    prompt_system.prompt_system_command(ctx)

    while True:
        user_input = prompt("> ", completer = completer)

        if user_input.strip() == "":
            continue

        if user_input.lower().startswith(title.TRIGGER):
            title.title_command(ctx)
            continue

        if user_input.lower().startswith(status.TRIGGER):
            status.status_command(ctx)
            continue

        if user_input.lower().startswith(distill.TRIGGER):
            distill.distill_session(ctx)
            continue

        if user_input.lower().startswith(prompt_system.TRIGGER):
            prompt_system.prompt_system_command(ctx)
            continue

        if user_input.lower().startswith(prompt_session.TRIGGER):
            prompt_session.prompt_session_command(ctx)
            continue

        if user_input.lower().startswith(compress.TRIGGER):
            compress.compress_command(ctx)
            continue

        if user_input.lower().startswith(files_tree.TRIGGER):
            files_tree.files_tree_command(user_input)
            continue

        if user_input.lower().startswith(export.TRIGGER):
            export.export_command(ctx)
            continue

        if user_input.lower().startswith(file.TRIGGER):
            file.file_command(user_input)
            continue

        if user_input.lower().startswith(list_tools.TRIGGER):
            list_tools.list_tools_command(registry)
            continue

        if user_input.lower().startswith(permissions.TRIGGER):
            args = user_input[len(permissions.TRIGGER):].strip()
            permissions.permissions_command(args)
            continue

        if user_input.lower().startswith(retry.TRIGGER):
            retry.retry_command(ctx)
            continue

        if user_input.lower().startswith(history.TRIGGER):
            history.history_command(ctx)
            continue

        if user_input.lower().startswith(save.TRIGGER):
            save.save_command(ctx)
            continue

        if user_input.lower().startswith(clear.TRIGGER):
            clear.clear_command(ctx)
            continue

        if user_input.lower().startswith(help.TRIGGER):
            help.help_command()
            continue

        if user_input.lower().startswith(quit.TRIGGER):
            quit.quit_command(ctx)
            break

        if user_input.lower().startswith(session.TRIGGER):
            session.session_command(memory)
            continue

        if user_input.lower().startswith(model.TRIGGER):
            model.model_command(ctx)
            continue

        if user_input.lower().startswith(provider_cmd.TRIGGER):
            provider_cmd.provider_command(ctx)
            continue

        try:
            memory.add_message("user", user_input)

            if len(user_input.split()) > 4 and not user_input.startswith("/"):
                if _is_complex_task(ctx.provider, user_input):
                    print("\033[2;37mPlanning...\033[0m")
                    _plan = _planning(ctx.provider, user_input)
                    memory.add_message("assistant", _plan["content"])
                    memory.session["token_count"] += _plan["token_count"]

            tools = [t.params for t in registry.list()] if ctx.provider.supports_tools() else None
            for _ in range(MAX_STEPS):
                response = ctx.provider.chat(memory.get_history(), tools=tools, stream=True)

                if response["type"] == "message":
                    memory.add_message("assistant", response["content"])
                    memory.session["token_count"] = response["token_count"]
                    break

                name = response["tool"]
                arguments = response["arguments"]

                memory.add_message(
                    "assistant",
                    "",
                    tool_calls=[{"function": {"name": name, "arguments": arguments}}]
                )
                print(f"\033[2;37mCalling tool: {name}\033[0m")

                try:
                    tool = registry.get(name)
                    result = tool.function(**arguments)
                except Exception as e:
                    result = {"stdout": "", "stderr": str(e), "returncode": 1}

                memory.add_message("tool", str(result), tool_name=name)
            else:
                print("\033[2;37mStopped: too many tool steps.\033[0m")


        except KeyboardInterrupt:
            print("\nInterrupted.")
            memory.save_session()
            continue

        except ValueError as e:
            print(f"ValueError: {e}")
            continue

        except Exception as e:
            print(f"Error: {e}")
            continue
