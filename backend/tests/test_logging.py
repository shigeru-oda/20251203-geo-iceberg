"""
Unit tests for logging configuration and functionality.
Tests that logging is properly configured and captures messages at appropriate levels.
"""
import logging
import os
from io import StringIO
from backend.config.logging_config import setup_logging, get_log_level, get_logger


def test_get_log_level_default():
    """Test that default log level is INFO when no environment variable is set."""
    # Clear any existing LOG_LEVEL env var
    old_value = os.environ.get("LOG_LEVEL")
    if "LOG_LEVEL" in os.environ:
        del os.environ["LOG_LEVEL"]
    
    try:
        level = get_log_level()
        assert level == logging.INFO
    finally:
        # Restore original value
        if old_value is not None:
            os.environ["LOG_LEVEL"] = old_value


def test_get_log_level_from_env():
    """Test that log level is read from environment variable."""
    test_cases = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    
    old_value = os.environ.get("LOG_LEVEL")
    
    try:
        for level_name, expected_level in test_cases.items():
            os.environ["LOG_LEVEL"] = level_name
            level = get_log_level()
            assert level == expected_level, f"Expected {expected_level} for {level_name}, got {level}"
    finally:
        # Restore original value
        if old_value is not None:
            os.environ["LOG_LEVEL"] = old_value
        elif "LOG_LEVEL" in os.environ:
            del os.environ["LOG_LEVEL"]


def test_get_log_level_invalid():
    """Test that invalid log level defaults to INFO."""
    old_value = os.environ.get("LOG_LEVEL")
    
    try:
        os.environ["LOG_LEVEL"] = "INVALID_LEVEL"
        level = get_log_level()
        assert level == logging.INFO
    finally:
        # Restore original value
        if old_value is not None:
            os.environ["LOG_LEVEL"] = old_value
        elif "LOG_LEVEL" in os.environ:
            del os.environ["LOG_LEVEL"]


def test_setup_logging():
    """Test that setup_logging configures logging correctly."""
    # Setup logging with DEBUG level
    setup_logging(log_level=logging.DEBUG)
    
    # Get a logger
    logger = get_logger("test_logger")
    
    # Verify logger is configured
    assert logger is not None
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test_logger"


def test_logger_captures_messages():
    """Test that logger captures messages at appropriate levels."""
    # Setup logging
    setup_logging(log_level=logging.DEBUG)
    
    # Get a logger
    logger = get_logger("test_capture")
    
    # Set logger level explicitly to DEBUG
    logger.setLevel(logging.DEBUG)
    
    # Add a string handler to capture log output
    log_capture = StringIO()
    handler = logging.StreamHandler(log_capture)
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    # Disable propagation to avoid duplicate messages
    logger.propagate = False
    
    # Log messages at different levels
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    
    # Get captured output
    log_output = log_capture.getvalue()
    
    # Verify messages were captured
    assert "Debug message" in log_output
    assert "Info message" in log_output
    assert "Warning message" in log_output
    assert "Error message" in log_output
    
    # Clean up
    logger.removeHandler(handler)
    logger.propagate = True


def test_logger_respects_log_level():
    """Test that logger respects configured log level."""
    # Setup logging with WARNING level
    setup_logging(log_level=logging.WARNING)
    
    # Get a logger
    logger = get_logger("test_level")
    
    # Add a string handler to capture log output
    log_capture = StringIO()
    handler = logging.StreamHandler(log_capture)
    handler.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    
    # Log messages at different levels
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    
    # Get captured output
    log_output = log_capture.getvalue()
    
    # Verify only WARNING and above were captured
    assert "Debug message" not in log_output
    assert "Info message" not in log_output
    assert "Warning message" in log_output
    assert "Error message" in log_output
    
    # Clean up
    logger.removeHandler(handler)
