"""Agent callbacks for monitoring and logging."""

from datetime import datetime
from typing import Optional

from google.adk.agents.callback_context import CallbackContext
from google.genai import types
from loguru import logger


def before_agent_callback(callback_context: CallbackContext) -> Optional[types.Content]:
    """
    Callback executed before agent processes request.

    Logs request details and tracks execution metrics.

    Args:
        callback_context: Contains state and context information

    Returns:
        None to continue with normal agent processing
    """
    state = callback_context.state
    timestamp = datetime.now()

    # Initialize metrics if not present
    if "request_counter" not in state:
        state["request_counter"] = 1
    else:
        state["request_counter"] += 1

    # Store start time for duration calculation
    state["request_start_time"] = timestamp

    # Get agent name from context if available
    agent_name = getattr(callback_context, "agent_name", "Unknown Agent")

    logger.debug(
        f"[BEFORE] {agent_name} processing request #{state['request_counter']} "
        f"at {timestamp.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}"
    )

    return None


def after_agent_callback(callback_context: CallbackContext) -> Optional[types.Content]:
    """
    Callback executed after agent completes request.

    Logs completion details and calculates execution duration.

    Args:
        callback_context: Contains state and context information

    Returns:
        None to continue with normal agent processing
    """
    state = callback_context.state
    timestamp = datetime.now()

    # Calculate request duration
    duration = None
    if "request_start_time" in state:
        duration = (timestamp - state["request_start_time"]).total_seconds()

    # Get agent name
    agent_name = getattr(callback_context, "agent_name", "Unknown Agent")

    # Log completion
    request_num = state.get("request_counter", "Unknown")
    log_msg = f"[AFTER] {agent_name} completed request #{request_num}"

    if duration is not None:
        log_msg += f" in {duration:.3f}s"

        # Track slow requests
        if duration > 1.0:
            logger.warning(f"Slow request detected: {log_msg}")
        else:
            logger.debug(log_msg)
    else:
        logger.debug(log_msg)

    return None


def error_agent_callback(
    callback_context: CallbackContext, error: Exception
) -> Optional[types.Content]:
    """
    Callback executed when agent encounters an error.

    Logs error details for debugging and monitoring.

    Args:
        callback_context: Contains state and context information
        error: The exception that occurred

    Returns:
        None to allow error to propagate
    """
    state = callback_context.state
    agent_name = getattr(callback_context, "agent_name", "Unknown Agent")
    request_num = state.get("request_counter", "Unknown")

    logger.error(
        f"[ERROR] {agent_name} failed on request #{request_num}: "
        f"{type(error).__name__}: {str(error)}"
    )

    return None
