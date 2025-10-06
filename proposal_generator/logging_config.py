import logging
from typing import Optional


def configure_logging(level: int = logging.INFO, *, force: bool = False) -> None:
    """Configure root logging for the application."""

    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        force=force,
    )


def get_logger(name: Optional[str] = None) -> logging.Logger:
    return logging.getLogger(name)
