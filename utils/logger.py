import logging
from pathlib import Path


def configure_logger() -> logging.Logger:
    """Configure application logging to both console and file."""

    log_directory = Path("logs")
    log_directory.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("bulk_image_resizer")
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers if configuration is called again.
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(
        log_directory / "application.log",
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger