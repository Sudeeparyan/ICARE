"""MCP client for filesystem operations."""

from __future__ import annotations

import asyncio
import os
from typing import Any, Optional

import httpx
from loguru import logger


class CircuitBreakerError(Exception):
    """Raised when circuit breaker is open."""

    pass


class CircuitBreaker:
    """Simple circuit breaker for MCP calls."""

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0,
    ):
        """Initialize circuit breaker.

        Args:
            failure_threshold: Number of failures before opening
            recovery_timeout: Seconds before attempting recovery
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.last_failure_time: Optional[float] = None
        self.is_open = False

    def record_success(self) -> None:
        """Record successful call."""
        self.failures = 0
        self.is_open = False

    def record_failure(self) -> None:
        """Record failed call."""
        self.failures += 1
        self.last_failure_time = asyncio.get_event_loop().time()

        if self.failures >= self.failure_threshold:
            self.is_open = True
            logger.warning(f"Circuit breaker opened after {self.failures} failures")

    def can_attempt(self) -> bool:
        """Check if call can be attempted."""
        if not self.is_open:
            return True

        # Check if recovery timeout has passed
        if self.last_failure_time is not None:
            elapsed = asyncio.get_event_loop().time() - self.last_failure_time
            if elapsed >= self.recovery_timeout:
                logger.info("Circuit breaker attempting recovery")
                self.is_open = False
                self.failures = 0
                return True

        return False


class FilesystemClient:
    """MCP client for filesystem operations.

    Provides read/write access to experiment configs and logs
    with retry logic and circuit breaker.
    """

    def __init__(
        self,
        endpoint: str,
        token: Optional[str] = None,
        token_env: Optional[str] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """Initialize filesystem client.

        Args:
            endpoint: MCP server endpoint URL
            token: Auth token (if not provided, reads from token_env)
            token_env: Environment variable name for token
            max_retries: Maximum retry attempts
            retry_delay: Initial retry delay in seconds
        """
        self.endpoint = endpoint.rstrip("/")
        self.max_retries = max_retries
        self.retry_delay = retry_delay

        # Get token from env if not provided
        if token is None and token_env:
            token = os.getenv(token_env)

        self.token = token
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(30.0),
            headers={"Authorization": f"Bearer {token}"} if token else {},
        )

        self._circuit_breaker = CircuitBreaker()

    async def _call_jsonrpc(
        self,
        method: str,
        params: Optional[dict[str, Any]] = None,
    ) -> Any:
        """Call JSON-RPC method with retry and circuit breaker.

        Args:
            method: RPC method name
            params: Method parameters

        Returns:
            RPC result

        Raises:
            CircuitBreakerError: If circuit breaker is open
            httpx.HTTPError: If request fails after retries
        """
        if not self._circuit_breaker.can_attempt():
            raise CircuitBreakerError("Circuit breaker is open")

        request_body = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or {},
        }

        last_error: Optional[Exception] = None

        for attempt in range(self.max_retries):
            try:
                response = await self._client.post(
                    f"{self.endpoint}/rpc",
                    json=request_body,
                )
                response.raise_for_status()

                result = response.json()
                if "error" in result:
                    raise ValueError(f"RPC error: {result['error']}")

                self._circuit_breaker.record_success()
                return result.get("result")

            except Exception as e:
                last_error = e
                logger.warning(
                    f"MCP call failed (attempt {attempt + 1}/{self.max_retries}): {e}"
                )

                if attempt < self.max_retries - 1:
                    # Exponential backoff
                    delay = self.retry_delay * (2**attempt)
                    await asyncio.sleep(delay)

        # All retries failed
        self._circuit_breaker.record_failure()
        raise last_error or Exception("All retries failed")

    async def read_file(self, path: str) -> str:
        """Read file contents.

        Args:
            path: File path relative to workspace

        Returns:
            File contents as string
        """
        result = await self._call_jsonrpc("fs.read", {"path": path})
        return result["content"]

    async def write_file(self, path: str, content: str) -> None:
        """Write file contents.

        Args:
            path: File path relative to workspace
            content: File content to write
        """
        await self._call_jsonrpc("fs.write", {"path": path, "content": content})

    async def list_dir(self, path: str = ".") -> list[str]:
        """List directory contents.

        Args:
            path: Directory path relative to workspace

        Returns:
            List of filenames
        """
        result = await self._call_jsonrpc("fs.list", {"path": path})
        return result["files"]

    async def exists(self, path: str) -> bool:
        """Check if file exists.

        Args:
            path: File path relative to workspace

        Returns:
            True if file exists
        """
        try:
            result = await self._call_jsonrpc("fs.exists", {"path": path})
            return result["exists"]
        except Exception:
            return False

    async def close(self) -> None:
        """Close HTTP client."""
        await self._client.aclose()
