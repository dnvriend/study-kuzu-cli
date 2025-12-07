"""Centralized logging configuration with multi-level verbosity support.

Provides a standardized logging setup that maps CLI verbosity flags
(-v, -vv, -vvv) to Python logging levels.

This module provides:
- setup_logging: Configure logging based on verbosity count
- get_logger: Get logger instance for a module

Key Components:
- setup_logging: Maps -v count to WARNING/INFO/DEBUG levels
- get_logger: Convenience wrapper for logging.getLogger()

Dependencies:
- logging: Python standard library logging

Related Modules:
- cli: Calls setup_logging() in main() entry point
- kuzu_demo: Uses get_logger() for module logging
- repl: Uses get_logger() for module logging

Verbosity Levels:
- 0 (no -v): WARNING - quiet mode, errors and warnings only
- 1 (-v): INFO - high-level operation logging
- 2 (-vv): DEBUG - detailed debugging information
- 3+ (-vvv): DEBUG + library internals (trace mode)

Example:
    >>> from study_kuzu_cli.logging_config import setup_logging, get_logger
    >>> setup_logging(verbose_count=1)  # -v flag
    >>> logger = get_logger(__name__)
    >>> logger.info("This will be shown")

Note:
    This code was generated with assistance from AI coding tools
    and has been reviewed and tested by a human.
"""

import logging
import sys


def setup_logging(verbose_count: int = 0) -> None:
    """Configure logging based on verbosity level.

    Maps CLI verbosity count to Python logging levels and configures
    both application and dependent library loggers.

    Args:
        verbose_count: Number of -v flags (0-3+).
            - 0: WARNING level (quiet mode)
            - 1: INFO level (normal verbose)
            - 2: DEBUG level (detailed debugging)
            - 3+: DEBUG + enable dependent library logging (trace mode)

    Calls:
        logging.basicConfig: Configure root logger

    Called By:
        cli.main: To set up logging at CLI entry point

    Example:
        >>> setup_logging(0)  # No -v flag: WARNING only
        >>> setup_logging(1)  # -v: INFO level
        >>> setup_logging(2)  # -vv: DEBUG level
        >>> setup_logging(3)  # -vvv: DEBUG + library internals

    See Also:
        get_logger: Get logger instance for a module
    """
    # Map verbosity count to logging levels
    if verbose_count == 0:
        level = logging.WARNING
    elif verbose_count == 1:
        level = logging.INFO
    elif verbose_count >= 2:
        level = logging.DEBUG
    else:
        level = logging.WARNING

    # Configure root logger
    logging.basicConfig(
        level=level,
        format="[%(levelname)s] %(message)s",
        stream=sys.stderr,
        force=True,  # Override any existing configuration
    )

    # Configure dependent library loggers at TRACE level (-vvv)
    # Add your project-specific library loggers here
    # Example:
    #   if verbose_count >= 3:
    #       logging.getLogger("requests").setLevel(logging.DEBUG)
    #       logging.getLogger("urllib3").setLevel(logging.DEBUG)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a module.

    Convenience wrapper around logging.getLogger() that ensures
    consistent logger naming across the application.

    Args:
        name: Module name (typically __name__).

    Returns:
        Logger instance configured by setup_logging().

    Calls:
        logging.getLogger: Get or create logger

    Called By:
        All modules: At module level for logging

    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Operation started")
        >>> logger.debug("Detailed operation info")

    See Also:
        setup_logging: Configure logging levels
    """
    return logging.getLogger(name)
