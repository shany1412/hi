"""Logging utilities for the application."""

import sys
from pathlib import Path
from typing import Optional

from loguru import logger

from app.config import get_settings


def setup_logger(
    log_level: Optional[str] = None,
    log_file: Optional[Path] = None,
) -> None:
    """
    Setup application logging.

    Args:
        log_level: Log level (DEBUG, INFO, WARNING, ERROR).
        log_file: Optional path to log file.
    """
    settings = get_settings()

    level = log_level or settings.LOG_LEVEL
    level_upper = level.upper()
    if level_upper not in ["DEBUG", "INFO", "WARNING", "ERROR"]:
        level = "INFO"
        level_upper = "INFO"

    logger.remove()

    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True,
    )

    if log_file is None:
        log_dir = settings.DATA_DIR / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "app_{time:YYYY-MM-DD}.log"

    log_file = Path(log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=level,
        rotation="1 day",
        retention="30 days",
        compression="zip",
        encoding="utf-8",
    )

    logger.info(f"Logger initialized: level={level}, log_file={log_file}")


def get_logger(name: str):
    """
    Get a logger instance for a module.

    Args:
        name: Module name (usually __name__).

    Returns:
        Logger instance.
    """
    try:
        settings = get_settings()
        if not hasattr(settings, "_logger_setup"):
            setup_logger()
            settings._logger_setup = True
    except Exception:
        if not logger.handlers:
            setup_logger()

    return logger.bind(name=name)


_default_logger_initialized = False


def _ensure_logger():
    """Ensure logger is initialized."""
    global _default_logger_initialized

    if not _default_logger_initialized:
        try:
            setup_logger()
            _default_logger_initialized = True
        except Exception:
            pass