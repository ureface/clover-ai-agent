from commands.base import CommandContext


TRIGGER = "/model"
DESCRIPTION = "Switch the active model"


def model_command(ctx: CommandContext):
    provider = ctx.provider
    models = provider.get_models()
    print("Available models:")

    for index, model in enumerate(models, 1):
        print(f"{index}. {model}")

    try:
        print(f"{len(models) + 1}. Exit")
        choice = int(input("Enter the number of the model you want to switch to: ")) - 1

        if choice == len(models):
            return

        if choice < 0 or choice >= len(models):
            raise ValueError("Invalid choice. Please enter a valid number.")

        new_model = models[choice]
        provider._get_model(new_model)
        print(f"Switched to : {new_model}")

    except ValueError as e:
        print(f"Invalid input: {e}")
        return
