from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import os

from .config import settings


def _create_file_handler(log_file: Path) -> RotatingFileHandler:
    handler = RotatingFileHandler(
        log_file,
        maxBytes=int(os.environ.get('LOG_MAX_BYTES', 5 * 1024 * 1024)),
        backupCount=int(os.environ.get('LOG_BACKUP_COUNT', 3)),
        encoding='utf-8',
    )
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    return handler


def configure_logging() -> None:
    level = os.environ.get('LOG_LEVEL', 'INFO').upper()
    logging.basicConfig(level=level)

    logger = logging.getLogger()
    log_file = settings.paths.logs_dir / 'python-automation.log'

    if not any(isinstance(handler, RotatingFileHandler) for handler in logger.handlers):
        logger.addHandler(_create_file_handler(log_file))
