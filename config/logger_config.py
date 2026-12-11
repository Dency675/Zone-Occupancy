import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_DIR / "logs"


def setup_logger():

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("ZoneOccupancy")

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    # General system log
    system_handler = RotatingFileHandler(
        LOG_DIR / "system.log",
        maxBytes=1_000_000,
        backupCount=5
    )

    system_handler.setLevel(logging.INFO)
    system_handler.setFormatter(formatter)

    # Error and warning log
    error_handler = RotatingFileHandler(
        LOG_DIR / "error.log",
        maxBytes=1_000_000,
        backupCount=5
    )

    error_handler.setLevel(logging.WARNING)
    error_handler.setFormatter(formatter)

    logger.addHandler(system_handler)
    logger.addHandler(error_handler)

    return logger
