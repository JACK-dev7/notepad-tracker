
"""Application configuration."""

import logging
import os


def get_bool(name: str, default: bool = False) -> bool:
    """Read a boolean environment variable."""
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {"true", "1", "yes", "on"}


class Config:
    """Default settings for local development."""

    SECRET_KEY = os.getenv(
        "NOTEPAD_SECRET_KEY",
        "local-notepad-development-key",
    )

    HOST = os.getenv("NOTEPAD_HOST", "127.0.0.1")
    PORT = int(os.getenv("NOTEPAD_PORT", "5000"))
    DEBUG = get_bool("NOTEPAD_DEBUG")

    LOG_LEVEL = os.getenv("NOTEPAD_LOG_LEVEL", "INFO").upper()

    GIT_AUTHOR_NAME = os.getenv(
        "NOTEPAD_GIT_AUTHOR_NAME",
        "Notepad Tracker",
    )

    GIT_AUTHOR_EMAIL = os.getenv(
        "NOTEPAD_GIT_AUTHOR_EMAIL",
        "notepad@localhost",
    )

    MAX_CONTENT_LENGTH = 2 * 1024 * 1024

    @classmethod
    def validate(cls) -> None:
        """Validate configuration before starting the application."""
        valid_levels = {
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL",
        }

        if cls.LOG_LEVEL not in valid_levels:
            raise ValueError(
                f"Invalid logging level: {cls.LOG_LEVEL}"
            )

        if not 1 <= cls.PORT <= 65535:
            raise ValueError("Port must be between 1 and 65535")

        if not cls.GIT_AUTHOR_NAME.strip():
            raise ValueError("Git author name cannot be empty")

        if not cls.GIT_AUTHOR_EMAIL.strip():
            raise ValueError("Git author email cannot be empty")
