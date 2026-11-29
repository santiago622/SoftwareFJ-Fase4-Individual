"""Centralized logging configuration for Software FJ."""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo


class ColombiaFormatter(logging.Formatter):
    """Format log timestamps using the Colombia local time zone."""

    def formatTime(self, record, datefmt=None):
        moment = datetime.fromtimestamp(record.created, ZoneInfo("America/Bogota"))
        return moment.strftime(datefmt or "%Y-%m-%d %H:%M:%S")


def get_logger() -> logging.Logger:
    """Return the application logger, writing events and errors to logs/."""
    logger = logging.getLogger("software_fj")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        log_dir = Path(__file__).resolve().parent.parent / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            log_dir / "software_fj.log", maxBytes=500_000, backupCount=3, encoding="utf-8"
        )
        handler.setFormatter(
            ColombiaFormatter("%(asctime)s | %(levelname)s | %(message)s", "%Y-%m-%d %H:%M:%S")
        )
        logger.addHandler(handler)
    return logger
