"""
logging_config.py
------------------
Sets up logging so every API request, response and error gets written
to a log file (logs/trading_bot.log) AND shown in the terminal (warnings/errors only).
"""

import logging
import os


def setup_logging(log_file: str = "logs/trading_bot.log") -> logging.Logger:
    log_dir = os.path.dirname(log_file)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.INFO)

    # Avoid adding duplicate handlers if setup_logging() gets called more than once
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Everything (INFO and above) goes to the log file
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Only warnings/errors get printed to the terminal (keeps CLI output clean)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger
