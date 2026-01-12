"""
Logging configuration for the Pet Health System.
Provides structured logging for explainability and audit trails.
"""

import logging
import os
import json
from datetime import datetime
from typing import Any, Dict


class StructuredFormatter(logging.Formatter):
    """
    Custom formatter that outputs structured JSON logs for better analysis.
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON.

        Args:
            record: Log record to format

        Returns:
            JSON-formatted log string
        """
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Add custom fields if present
        if hasattr(record, "risk_level"):
            log_data["risk_level"] = record.risk_level
        if hasattr(record, "keywords"):
            log_data["keywords"] = record.keywords
        if hasattr(record, "query_id"):
            log_data["query_id"] = record.query_id

        return json.dumps(log_data)


class StandardFormatter(logging.Formatter):
    """
    Standard readable formatter for console output.
    """

    def __init__(self):
        super().__init__(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )


def setup_logging(
    log_level: str = None,
    log_file: str = None,
    structured: bool = False
) -> None:
    """
    Configure logging for the application.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Path to log file (if None, uses logs/pet_health_system.log)
        structured: If True, use structured JSON logging
    """
    # Get log level from env or parameter
    level_name = log_level or os.getenv("LOG_LEVEL", "INFO")
    level = getattr(logging, level_name.upper(), logging.INFO)

    # Create logs directory if needed
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # Default log file
    if log_file is None:
        timestamp = datetime.now().strftime("%Y%m%d")
        log_file = os.path.join(log_dir, f"pet_health_system_{timestamp}.log")

    # Choose formatter
    if structured:
        formatter = StructuredFormatter()
    else:
        formatter = StandardFormatter()

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Remove existing handlers
    root_logger.handlers = []

    # Console handler (always standard format for readability)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(StandardFormatter())
    root_logger.addHandler(console_handler)

    # File handler (can be structured or standard)
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    # Log startup message
    logging.info(f"Logging initialized - Level: {level_name}, File: {log_file}")


def log_query_processing(
    logger: logging.Logger,
    query: str,
    risk_level: str,
    keywords: list,
    query_id: str = None
) -> None:
    """
    Log query processing with structured data for explainability.

    Args:
        logger: Logger instance
        query: User query (truncated for privacy)
        risk_level: Classified risk level
        keywords: Detected keywords
        query_id: Optional unique query identifier
    """
    # Truncate query for privacy
    truncated_query = query[:100] + "..." if len(query) > 100 else query

    log_record = logger.makeRecord(
        name=logger.name,
        level=logging.INFO,
        fn="",
        lno=0,
        msg=f"Query processed - Risk: {risk_level}",
        args=(),
        exc_info=None
    )

    # Add custom fields
    log_record.risk_level = risk_level
    log_record.keywords = keywords
    if query_id:
        log_record.query_id = query_id

    logger.handle(log_record)
