from commands.base import CommandContext
from commands import model
from llm.openai_provider import OpenAIProvider
from llm.ollama_provider import OllamaProvider
from config.loader import get_cfg


TRIGGER = "/provider"
DESCRIPTION = "Switch the active provider"
PROVIDERS = {
    "ollama": OllamaProvider,
    "openai": OpenAIProvider,
}

def provider_command(ctx: CommandContext):
    names = list(PROVIDERS.keys())

    for index, name in enumerate(names, 1):
        print(f"{index}. {name}")
    try:
        print(f"{len(names) + 1}. Exit")
        choice = int(input("Enter the number of the provider you want to switch to: ")) - 1

        if choice == len(names):
            return

        if choice < 0 or choice >= len(names):
            raise ValueError("Invalid choice. Please enter a valid number.")

        cfg = get_cfg()
        name = names[choice]
        if name == "ollama":
            new_provider = OllamaProvider(model=cfg.MODEL, base_url=cfg.BASE_URL)
        elif  name == "openai":
            api_key = input("Enter you'r OpenAI API key: ").strip()
            new_provider = OpenAIProvider(model="", base_url="https://api.openai.com/v1", api_key=api_key)
        else:
            print(f"Unknown provider: {name}")
            return

        ctx.provider = new_provider
        print(f"Switched to: {name}")
        model.model_command(ctx)

    except ValueError as e:
        print(f"Invalid input: {e}")
        return
