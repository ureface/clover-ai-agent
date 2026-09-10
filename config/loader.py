import os


def get_cfg():
    try:
        import config.config_local as cfg
    except ImportError:
        import config.settings as cfg
    return cfg

def load_config():
    cfg = get_cfg()
    system_prompt = cfg.SYSTEM_PROMPT

    if os.path.exists(cfg.ROOT_PATH):
        with open(cfg.ROOT_PATH) as f:
            content = f.read().strip()

            if content:
                system_prompt = content
    return cfg.MODEL, cfg.BASE_URL, cfg.API_KEY, system_prompt
