"""Structured logging configuration."""
import logging
import sys
from typing import Optional
from pythonjsonlogger import jsonlogger
from ..config import settings


class SanitizingFilter(logging.Filter):
    """Filter to prevent logging of sensitive information."""

    SENSITIVE_KEYS = {
        "password",
        "token",
        "secret",
        "api_key",
        "apikey",
        "authorization",
        "device_token",
        "pairing_code",
    }

    def filter(self, record: logging.LogRecord) -> bool:
        """Sanitize log record to remove sensitive data."""
        if hasattr(record, "msg"):
            msg_lower = str(record.msg).lower()
            for key in self.SENSITIVE_KEYS:
                if key in msg_lower:
                    # Log that sensitive data was redacted
                    record.msg = f"[REDACTED: Message contained sensitive key '{key}']"
                    break
        return True


def setup_logging(log_level: Optional[str] = None) -> None:
    """Configure application logging."""
    level = log_level or settings.LOG_LEVEL
    log_format = settings.LOG_FORMAT

    # Create handler
    handler = logging.StreamHandler(sys.stdout)

    # Set formatter based on configuration
    if log_format == "json":
        formatter = jsonlogger.JsonFormatter(
            "%(timestamp)s %(level)s %(name)s %(message)s %(pathname)s %(lineno)d",
            rename_fields={"levelname": "level", "asctime": "timestamp"},
        )
    else:
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    handler.setFormatter(formatter)

    # Add sanitizing filter
    handler.addFilter(SanitizingFilter())

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(handler)

    # Reduce noise from third-party libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("slowapi").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)


# Audit logging helper
def log_security_event(
    event_type: str,
    user_id: Optional[int] = None,
    details: Optional[dict] = None,
) -> None:
    """Log security-relevant events."""
    logger = get_logger("security")
    logger.info(
        f"Security event: {event_type}",
        extra={
            "event_type": event_type,
            "user_id": user_id,
            "details": details or {},
        },
    )
