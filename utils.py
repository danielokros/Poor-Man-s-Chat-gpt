import logging
import colorlog
from config import Config


def get_logger(name: str):
    logger = logging.getLogger(name)

    # If it already has handlers, don't add another (avoid duplication)
    if logger.hasHandlers():
        return logger

    if Config.CHAT_MODE:
        logger.setLevel(logging.ERROR)
    else:
        logger.setLevel(logging.INFO)

    handler = logging.StreamHandler()

    # Colored formatting
    formatter = colorlog.ColoredFormatter(
        "%(log_color)s%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%H:%M:%S",
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "red,bg_white",
        },
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger
