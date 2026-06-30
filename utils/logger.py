"""
NeuroTwin AI - Centralized Enterprise Logging.
Configures stream and rotating file handlers to record structured logs
to console and logs/platform.log.
"""

import os
import logging
from logging.handlers import RotatingFileHandler
import sys

# Ensure logs directory exists relative to settings
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOGS_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOGS_DIR, "platform.log")

# Create logger
logger = logging.getLogger("NeuroTwinAI")
logger.setLevel(logging.INFO)

# Avoid adding multiple handlers if logger is already initialized
if not logger.handlers:
    # Formatter: [Timestamp] [Level] [SourceFile:Line] - Message
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console Handler (sys.stdout to prevent collision in multi-threading)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Rotating File Handler (Max size: 5MB, keeps up to 5 backups)
    try:
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"CRITICAL: Failed to initialize file logging handler: {e}", file=sys.stderr)

logger.info("NeuroTwin AI Central Logger initialized successfully.")
