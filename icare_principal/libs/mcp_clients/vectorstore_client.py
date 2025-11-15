"""MCP client for vector store operations."""

from __future__ import annotations

import os
from typing import Any, Optional

import httpx
import numpy as np
import numpy.typing as npt
from loguru import logger

from .filesystem_client import CircuitBreaker


class VectorStoreClient:
    """MCP client for vector store operations.

    Stores and retrieves embeddings for intent patterns,
    enabling similarity search and pattern matching.
    """

    def __init__(
        self,
        endpoint: str,
        token: Optional[str] = None,
        token_env: Optional[str] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """Initialize vector store client.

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
        """Call JSON-RPC method."""
        request_body = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or {},
        }

        response = await self._client.post(
            f"{self.endpoint}/rpc",
            json=request_body,
        )
        response.raise_for_status()

        result = response.json()
        if "error" in result:
            raise ValueError(f"RPC error: {result['error']}")

        return result.get("result")

    async def store_embedding(
        self,
        key: str,
        embedding: npt.NDArray[np.float32],
        metadata: Optional[dict[str, Any]] = None,
    ) -> None:
        """Store embedding vector.

        Args:
            key: Unique identifier for embedding
            embedding: Float32 embedding vector
            metadata: Optional metadata dict
        """
        await self._call_jsonrpc(
            "vectorstore.store",
            {
                "key": key,
                "embedding": embedding.tolist(),
                "metadata": metadata or {},
            },
        )

    async def retrieve_embedding(self, key: str) -> Optional[npt.NDArray[np.float32]]:
        """Retrieve embedding by key.

        Args:
            key: Embedding identifier

        Returns:
            Float32 embedding vector or None if not found
        """
        try:
            result = await self._call_jsonrpc("vectorstore.retrieve", {"key": key})
            if result is None:
                return None
            return np.array(result["embedding"], dtype=np.float32)
        except Exception as e:
            logger.warning(f"Failed to retrieve embedding {key}: {e}")
            return None

    async def search_similar(
        self,
        query: npt.NDArray[np.float32],
        top_k: int = 10,
        threshold: float = 0.7,
    ) -> list[tuple[str, float]]:
        """Search for similar embeddings.

        Args:
            query: Query embedding vector
            top_k: Number of results to return
            threshold: Minimum similarity threshold

        Returns:
            List of (key, similarity_score) tuples
        """
        result = await self._call_jsonrpc(
            "vectorstore.search",
            {
                "query": query.tolist(),
                "top_k": top_k,
                "threshold": threshold,
            },
        )
        return [(r["key"], r["score"]) for r in result["results"]]

    async def delete_embedding(self, key: str) -> bool:
        """Delete embedding by key.

        Args:
            key: Embedding identifier

        Returns:
            True if deleted, False if not found
        """
        try:
            result = await self._call_jsonrpc("vectorstore.delete", {"key": key})
            return result["deleted"]
        except Exception as e:
            logger.warning(f"Failed to delete embedding {key}: {e}")
            return False

    async def close(self) -> None:
        """Close HTTP client."""
        await self._client.aclose()
