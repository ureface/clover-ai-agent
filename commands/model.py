from rich.panel import Panel
from rich.console import Console
from commands.base import CommandContext


TRIGGER = "/model"
DESCRIPTION = "Switch the active model"
console = Console()

def model_command(ctx: CommandContext):
    provider = ctx.provider
    models = provider.get_models()
    lines = []

    for index, model in enumerate(models, 1):
        lines.append(f"{index}. {model}")

    console.print(Panel("\n".join(lines), title="/models available", border_style="salmon1"))
    console.print(Panel(f"(e) Exit", border_style="red"))
    console.print(Panel(f"{ctx.provider.model} (Current model for this session.)", border_style="green3"))

    choice = input("Enter the number of the model you want to switch to: ").strip().lower()
    if choice.lower() == "e":
        return

    try:

        choice = int(choice) - 1
        if choice == len(models):
            return

        if choice < 0 or choice >= len(models):
            raise ValueError("Invalid choice. Please enter valid number or 'e' to exit.")

        new_model = models[choice]
        provider._get_model(new_model)
        ctx.memory.session["model"] = new_model
        ctx.memory.save_session()
        print(f"Switched to : {new_model}")

    except ValueError as e:
        print(f"Invalid input: {e}")
        return
