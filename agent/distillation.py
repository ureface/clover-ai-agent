def should_distill(history: list[dict], min_user_messages: int) -> bool:
    user_messages = sum(1 for m in history if m["role"] == "user")
    return user_messages >= min_user_messages
