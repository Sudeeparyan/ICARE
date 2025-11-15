"""Utility functions for ICARE Principal multi-agent system."""

import asyncio
from typing import Any, Dict, Optional
from loguru import logger


def format_agent_stats(stats: Dict[str, Any]) -> str:
    """
    Format agent statistics for display.

    Args:
        stats: Agent statistics dictionary

    Returns:
        Formatted string representation
    """
    lines = []
    lines.append(f"Agent ID: {stats.get('agent_id', 'Unknown')}")

    if "agent_level" in stats:
        lines.append(f"Level: {stats['agent_level']}")

    if "scenario" in stats:
        lines.append(f"Scenario: {stats['scenario']}")

    if "active" in stats:
        lines.append(f"Active: {stats['active']}")

    if "active_children" in stats:
        lines.append(f"Active Children: {stats['active_children']}")

    if "pending_tasks" in stats:
        lines.append(f"Pending Tasks: {stats['pending_tasks']}")

    if "tasks_completed" in stats:
        lines.append(f"Completed Tasks: {stats['tasks_completed']}")

    if "tasks_failed" in stats:
        lines.append(f"Failed Tasks: {stats['tasks_failed']}")

    if "avg_execution_time_ms" in stats:
        lines.append(f"Avg Execution Time: {stats['avg_execution_time_ms']:.2f}ms")

    return "\n".join(lines)


def calculate_success_rate(completed: int, failed: int) -> float:
    """
    Calculate task success rate.

    Args:
        completed: Number of completed tasks
        failed: Number of failed tasks

    Returns:
        Success rate as percentage (0-100)
    """
    total = completed + failed
    if total == 0:
        return 100.0
    return (completed / total) * 100.0


class CircuitBreaker:
    """
    Circuit breaker for handling repeated failures.

    Prevents cascading failures by temporarily disabling failing operations.
    """

    def __init__(
        self,
        failure_threshold: int = 5,
        timeout: float = 60.0,
        name: str = "circuit_breaker",
    ):
        """
        Initialize circuit breaker.

        Args:
            failure_threshold: Number of failures before opening circuit
            timeout: Time in seconds before attempting to close circuit
            name: Circuit breaker name for logging
        """
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.name = name

        self._failure_count = 0
        self._last_failure_time: Optional[float] = None
        self._is_open = False

    def record_success(self) -> None:
        """Record successful operation."""
        self._failure_count = 0
        self._is_open = False
        logger.debug(f"Circuit breaker '{self.name}' recorded success")

    def record_failure(self) -> None:
        """Record failed operation."""
        self._failure_count += 1
        self._last_failure_time = asyncio.get_event_loop().time()

        if self._failure_count >= self.failure_threshold:
            self._is_open = True
            logger.warning(
                f"Circuit breaker '{self.name}' opened after "
                f"{self._failure_count} failures"
            )

    def is_open(self) -> bool:
        """
        Check if circuit breaker is open.

        Returns:
            True if circuit is open (operation should be blocked)
        """
        if not self._is_open:
            return False

        # Check if timeout has elapsed
        if self._last_failure_time is not None:
            current_time = asyncio.get_event_loop().time()
            if current_time - self._last_failure_time >= self.timeout:
                logger.info(f"Circuit breaker '{self.name}' attempting to close")
                self._is_open = False
                self._failure_count = 0
                return False

        return True

    async def call(self, func, *args, **kwargs):
        """
        Call function with circuit breaker protection.

        Args:
            func: Function to call
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Function result

        Raises:
            RuntimeError: If circuit breaker is open
        """
        if self.is_open():
            raise RuntimeError(
                f"Circuit breaker '{self.name}' is open, operation blocked"
            )

        try:
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
            self.record_success()
            return result
        except Exception as e:
            self.record_failure()
            raise e


async def retry_with_backoff(
    func,
    max_retries: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    *args,
    **kwargs,
):
    """
    Retry function with exponential backoff.

    Args:
        func: Function to retry
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay in seconds
        backoff_factor: Multiplier for delay after each retry
        *args: Positional arguments for func
        **kwargs: Keyword arguments for func

    Returns:
        Function result

    Raises:
        Last exception if all retries fail
    """
    delay = initial_delay
    last_exception = None

    for attempt in range(max_retries + 1):
        try:
            if asyncio.iscoroutinefunction(func):
                return await func(*args, **kwargs)
            else:
                return func(*args, **kwargs)
        except Exception as e:
            last_exception = e

            if attempt < max_retries:
                logger.warning(
                    f"Attempt {attempt + 1}/{max_retries + 1} failed: {e}. "
                    f"Retrying in {delay:.1f}s..."
                )
                await asyncio.sleep(delay)
                delay *= backoff_factor
            else:
                logger.error(f"All {max_retries + 1} attempts failed. Last error: {e}")

    raise last_exception


def validate_agent_id(agent_id: int, level: str) -> bool:
    """
    Validate agent ID follows convention for hierarchy level.

    Args:
        agent_id: Agent identifier
        level: Agent level (PRINCIPAL, PARENT, CHILD)

    Returns:
        True if valid, False otherwise
    """
    if level == "PRINCIPAL":
        return 1 <= agent_id <= 99
    elif level == "PARENT":
        return 100 <= agent_id <= 999
    elif level == "CHILD":
        return agent_id >= 1000
    return False


def get_agent_level_from_id(agent_id: int) -> str:
    """
    Determine agent level from ID.

    Args:
        agent_id: Agent identifier

    Returns:
        Agent level string
    """
    if 1 <= agent_id <= 99:
        return "PRINCIPAL"
    elif 100 <= agent_id <= 999:
        return "PARENT"
    elif agent_id >= 1000:
        return "CHILD"
    return "UNKNOWN"


def format_timestamp_ms(ts_ms: int) -> str:
    """
    Format timestamp in milliseconds to human-readable string.

    Args:
        ts_ms: Timestamp in milliseconds since epoch

    Returns:
        Formatted timestamp string
    """
    from datetime import datetime

    dt = datetime.fromtimestamp(ts_ms / 1000.0)
    return dt.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def merge_dicts(base: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deep merge two dictionaries.

    Args:
        base: Base dictionary
        updates: Updates to merge

    Returns:
        Merged dictionary
    """
    result = base.copy()

    for key, value in updates.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value

    return result
