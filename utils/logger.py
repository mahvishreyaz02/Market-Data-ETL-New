import logging
import os
from datetime import datetime

# Constant for the logs directory
LOGS_DIR = "logs"


def get_logger(name="etl_logger"):
    """
    Configures and returns a logger with file and console handlers

    Creates a 'logs' directory if it doesn't exist. Log files are
    named 'etl_YYYYMMDD.log' and stored in the LOGS_DIR.
    Logs are also printed to the console


    Args:
        name: The name for the logger. Defaults to "etl_logger"

    """
    os.makedirs(LOGS_DIR, exist_ok=True)
    log_filename = datetime.now().strftime(
        os.path.join(LOGS_DIR, "etl_%Y%m%d.log")
    )

    # Configure logging
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler(log_filename),  # writes logs to a file
            logging.StreamHandler()             # prints logs to console
        ]
    )

    logger = logging.getLogger(name)
    return logger