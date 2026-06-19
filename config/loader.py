def load_config():
    try:
        import config.config_local as cfg
    except ImportError:
        import config.settings as cfg
    return cfg.MODEL, cfg.BASE_URL, cfg.SYSTEM_PROMPT
